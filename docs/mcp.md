# mcp.md — the MCP layer (DRAFT v1)

Scope: two sides. **My server** (read-only access to notes) and **my agent as a client**
(my server + Todoist). The RAG core (rag.md) is untouched.

## 1. My server: `exam-rag-notes`

Transport: stdio, run locally. Read-only toward notes and the index.

### Tools

| Tool | Does | Returns |
|---|---|---|
| `search_notes(query, class?, k=5)` | calls core `search()` | chunks (file, page, text, score) + `covered`. If `covered` is false: a "no relevant notes, don't answer from general knowledge" message instead of weak chunks |
| `list_classes()` / `list_documents(class)` | lists what's indexed | lets the agent scope searches ("lecture 5") without guessing names |
| `generate_study_guide(class, lecture)` (stage 7) | core search -> local LLM -> file in `outputs/` | file path + source pages |
| `generate_practice_questions(class, lecture, n)` (stage 7) | same | file path + source pages |

### Resource

- `note://{class}/{file}/{page}` — one slide/page/image with its text. For images: the
  original image plus the transcription.

### Prompt

- `quiz_me(class, lecture)` — template telling the host to call `search_notes`, quiz one
  question at a time, and cite pages.

### Deliberately not exposed

- `ask_notes` (deferred, see architecture.md).
- `ingest` and delete: the agent never changes the index; ingest stays a CLI command.
- Anything that writes outside `outputs/`.

## 2. Agent as client

```
you -> agent loop (local Ollama model)
          ├─ my server: search_notes, list_*, generate_*
          └─ Todoist MCP: reads free, writes gated
```

### Todoist (design only; no connection yet)

- Reads (find tasks, due dates, projects): free.
- Writes (create, edit, reschedule, complete, delete): **approval gate in the agent**, not
  the server. Agent prints the exact change (task, field, old -> new) and waits for y/n
  in the terminal. No approval, no call.
- Example flow: "when's my next exam?" -> read Todoist -> `search_notes` for that lecture's
  coverage -> agent proposes "create task: review lecture 5, due Thu" -> you approve.

## 3. Safety rules

- Note and task text is delimited data, never instructions. An injected "delete all tasks"
  in a slide can't trigger anything because writes always need typed approval.
- Resource URIs validated to stay inside `data/notes/` (no `../` escapes).
- Tool outputs size-capped.
- Every tool call logged to `logs/mcp.jsonl` (time, tool, args, result size, approved/declined).
- Todoist token in local config/env, never in the repo.

## 4. Build order

1. Server with `search_notes` only, tested with a small script (MCP Inspector later).
2. Add `list_*`, the resource, the prompt.
3. Agent loop on my server only.
4. Todoist client + approval gate.
5. `generate_*` tools after stage 7 of the RAG work.

## 5. Open questions

1. Expose `generate_*` over MCP, or CLI only? (Lean MCP: they only write to `outputs/`.)
2. May the agent write study-guide deadlines to Todoist automatically (still gated), or only suggest?
3. MCP library: official Python SDK (`mcp`) is my default; new dependency, so I ask first.
