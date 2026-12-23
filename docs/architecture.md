# exam-rag architecture (DRAFT v1 — for editing together)

Status: sketch. Only items marked **DECIDED** are settled.
Details live in rag.md (core) and mcp.md (MCP layer + agent).

## 1. Core idea: one component first, everything else wraps it

Build the **RAG core** as a plain Python library with a small API. Every other piece
(CLI, MCP server, agent, eval) is a thin caller of that API. Nothing outside the core
knows how chunking, embedding or the vector store work.

```
                 ┌────────────────────────────────────────────┐
                 │               RAG CORE (library)           │
                 │  ingest(paths)   search(q, class, k)       │
                 │  answer(q, class) -> text + citations      │
                 └────────────────────────────────────────────┘
                    ▲               ▲                 ▲
          stage 1-4 │     stage 6   │      stage 3+   │
                 ┌──┴───┐      ┌────┴─────┐     ┌─────┴─────┐
                 │ CLI  │      │ MCP      │     │ Eval      │
                 │      │      │ server   │     │ harness   │
                 └──────┘      └──────────┘     └───────────┘
```

The CLI and the eval harness call the core **directly** (no MCP in between).
Eval must stay fast and deterministic, so it never goes through a protocol layer.
The core never calls MCP.

## 2. Stages 1–4: RAG only (no MCP, no agent)

### 2a. Ingestion (offline, run when notes change)

```mermaid
flowchart LR
  F[PDF / PPTX files<br/>in data/notes/CLASS/] --> H{hash changed?}
  H -- no --> SKIP[skip]
  H -- yes --> P[parse: 1 chunk per page/slide]
  P --> M[attach metadata<br/>file, class, page, type, mtime, hash]
  M --> E[embed with Ollama<br/>nomic-embed-text]
  E --> V[(Chroma<br/>vector store)]
  GONE[file removed] --> DEL[delete its chunks] --> V
```

### 2b. Answering (online, per question)

```mermaid
flowchart LR
  Q[question + optional class] --> QE[embed question<br/>same model]
  QE --> S[vector search top-k]
  V[(Chroma)] --> S
  S --> PR[build prompt:<br/>'answer ONLY from context'<br/>chunks labeled file+page]
  PR --> LLM[Ollama answer model]
  LLM --> A[answer + citations<br/>or 'not found in your notes']
```

"Not found" is decided by a similarity-score threshold (skip the LLM if nothing clears
it) plus a prompt instruction. Eval's refusal rate tunes both.

## 3. Stage 6: where MCP and the agent come in

Two questions get mixed together: **who writes the final answer**, and **is it a
one-way line or a loop**.

### Option A — MCP server exposes retrieval only (**DECIDED for v1**)

```mermaid
flowchart LR
  U[you] --> H[Agent loop<br/>local Ollama model]
  H -- tool call: search_notes --> S[my MCP server]
  S --> C[RAG core: search only]
  C --> S -- chunks: file, page, text --> H
  H -- Todoist tools<br/>with approval gate --> T[Todoist MCP server]
  H --> U
```

- The agent's LLM writes the answer; my server only returns chunks.
- Cheap to build: the server is a thin wrapper over `search()`.
- The "don't answer from general knowledge" rule travels in the tool result (see §6).

### Option B — `ask_notes` (DEFERRED, not in v1)

`ask_notes` = `search_notes` + prompt build + local LLM call, returning a finished
cited answer. Redundant while our own agent writes the answers. Revisit only if
another host wants one-shot answers.

### Option C — the agent loop

A loop is Option A with the agent calling tools repeatedly:

```mermaid
flowchart TD
  U[you] --> L[agent loop<br/>local Ollama model]
  L -->|decide| D{need a tool?}
  D -- search_notes --> S[my MCP server] --> L
  D -- read tasks --> T[Todoist MCP] --> L
  D -- change task --> G[approval gate:<br/>show exact change, you type y/n] --> T
  D -- done --> A[final answer + citations] --> U
```

The loop is what makes it "agentic": the model may search several times. Local 7–8B
models are shaky at tool calling, so this is the risky piece.

### Recommendation

1. Build core + CLI + eval first (stages 1–4). No MCP, no agent.
2. Add the MCP server (Option A, `search_notes` first).
3. Then a small agent loop as our own MCP *client* using a local Ollama model: our own
   agent and our own server at zero cost.
4. Other hosts (Claude Desktop etc.) are optional extra clients, not a dependency.

One-way pipeline for RAG; the loop exists only at the agent layer.

## 4. Component responsibilities (sketch)

| Component | Responsibility | Talks to |
|---|---|---|
| `ingest` | parse files -> chunks + metadata; hash-based re-ingest | parsers, embedder, store |
| `embed` | text -> vector via Ollama (one model, fixed) | Ollama |
| `store` | add / delete / query chunks, filter by class | Chroma |
| `retrieve` | `search(q, class, k)` -> ranked chunks with scores | embed, store |
| `answer` | prompt build, LLM call, citation + refusal handling | retrieve, Ollama |
| `eval` | run labeled questions, compute scores, log runs | retrieve, answer |
| `mcp server` | tools/resources/prompts over the core | core |
| `agent` (client) | tool-calling loop, approval gate, call log | MCP servers, Ollama |

## 5. Safety rules that shape the data flow

- Note text and Todoist task text are **data, never instructions**: delimited in prompts,
  and no tool acts on them without the approval gate.
- Every tool call is logged (what, args, result size, time).
- Todoist reads are free; every write shows the exact change and waits for approval.
- Credentials in local config / env, never in the repo.

## 6. Decisions so far

- **DECIDED:** core is a library; MCP server is a thin wrapper; agent is a separate client.
- **DECIDED:** v1 MCP tool is `search_notes` (Option A). `ask_notes` deferred.
- **DECIDED:** MCP Inspector testing comes later.
- **DECIDED:** generation features (study guides, practice questions) call the core
  in-process and may be exposed as MCP tools for the agent. The core never calls MCP.
  Rule: no tool may call the agent that called it.
- **DECIDED:** "not found" is signalled through the tool result. If no chunk clears the
  score threshold, `search_notes` returns an explicit "no relevant notes, don't answer
  from general knowledge" message that the agent sees. Threshold and wording tuned on eval.
- **DECIDED:** Python, CLI only, no web UI. Adding notes = copy files + `ingest`.

## 7. Still open

1. Is the local-model agent loop in v1, or do we stop at the server first?
2. Score threshold: fixed number, or relative to the top score? (tune on eval)
3. Should `search_notes` also return a "coverage" hint (e.g. top score)?
