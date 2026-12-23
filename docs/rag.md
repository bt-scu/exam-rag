# rag.md — the RAG core (DRAFT v1)

Scope: everything needed to answer a question from notes, with no MCP and no agent.
See architecture.md for how this gets wrapped later.

## 1. Four parts, one interface

| Part | Job | Runs | Who writes it |
|---|---|---|---|
| **Ingestion** | files -> chunks + metadata -> embeddings -> store | offline, on demand | you (outline + hints from me) |
| **Retrieval** | question -> top-k chunks with scores | per question | you |
| **Generation** | chunks + question -> cited answer or "not found" | per question | you (prompt) / me (Ollama client boilerplate) |
| **Eval harness** | labeled questions -> scores | on demand | you (metrics), me (runner/log boilerplate) |

Eval is not a pipeline step: it calls retrieval and generation and measures them.

## 2. Interface (what the rest of the project may call)

```python
ingest(notes_dir) -> IngestReport          # added / updated / removed / skipped
search(query, class_=None, k=5) -> SearchResult   # chunks + scores + `covered: bool`
answer(query, class_=None) -> Answer       # text, citations, refused: bool
```

`search` is what MCP will expose later. `answer` is for the CLI and eval.

## 3. "UI": CLI only

```
exam-rag ingest [--class CLASS]      # scan data/notes/, update the store
exam-rag search "query" [--class C] [-k 5]   # show chunks, no LLM (debugging)
exam-rag ask "question" [--class C]  # full answer with citations
exam-rag eval [--config NAME]        # run the frozen question set, log scores
```

Adding notes = copy files into `data/notes/<class>/`, then `ingest`. No upload UI.

## 4. Ingestion

1. Walk `data/notes/<class>/`, hash each file.
2. Hash unchanged -> skip. Changed -> delete its old chunks, re-add. File gone -> delete its chunks.
3. Parse: one chunk per PDF page / PPTX slide (stage 5 adds images).
4. Attach metadata (below), embed text with the one fixed Ollama embedding model, store.

Edge cases to decide: slides with almost no text (title slide), scanned PDFs with no
text layer (-> stage 5 OCR), speaker notes in PPTX (include? default yes, tagged).

### Chunk schema (draft)

```json
{
  "id": "<file_hash>:<page>",
  "text": "...",
  "file": "data/notes/cs101/lec03.pdf",
  "class": "cs101",
  "page": 14,
  "doc_type": "pdf | pptx | image",
  "mtime": "2026-12-20T10:00:00Z",
  "file_hash": "sha256..."
}
```

## 5. Retrieval

1. Embed query with the same model as chunks.
2. Vector search top-k in Chroma, optional filter `class == C`.
3. Return chunks + similarity scores.
4. `covered = top_score >= threshold` (tuned on eval; see open questions).

v1 is vector search only. BM25, reranking, HyDE are later experiments measured against this.

## 6. Generation

- Prompt: system rules ("answer only from the context; cite file+page; otherwise say
  'not found in your notes'") + chunks each labeled `[file, p.N]` + the question.
- Chunk text is wrapped as data (delimited), never treated as instructions.
- If `covered` is false: skip the LLM, return "not found in your notes".
- Output: answer text + citations list parsed from the labels.

## 7. Eval harness

- `eval/questions.jsonl`, 30–50 hand-labeled, then **frozen** (hash recorded).
- Types: concept, identifier ("slide 14"), unanswerable, (stage 5) image.
- Retrieval metrics: recall@k, MRR. Answer metrics: citation match, key-fact
  containment, refusal rate. Faithfulness via LLM judge, spot-checked by hand.
- Every run appends to `eval/runs.jsonl`: config (models, k, threshold, chunking) + scores + date.
- Rule: change one thing per experiment, compare to baseline.

### Question schema (draft)

```json
{"id":"q012","question":"...","type":"concept|identifier|unanswerable|image",
 "class":"cs101","answerable":true,
 "answer_pages":[{"file":"lec03.pdf","page":14}],
 "key_facts":["..."]}
```

## 8. Repo layout (proposal)

```
src/exam_rag/   config.py  cli.py  embed.py  store.py  retrieve.py  answer.py  llm.py
                ingest/ scan.py  parse_pdf.py  parse_pptx.py  parse_image.py (stage 5)
src/exam_rag_mcp/   server.py  agent.py  approval.py     (stage 6; imports exam_rag, never reverse)
eval/           questions.jsonl  metrics.py  run_eval.py  runs.jsonl
tests/          test_scan.py  test_parse.py  test_metrics.py
data/ outputs/ logs/   (gitignored)
docs/
```

Everything tunable (models, k, threshold, paths) lives in `config.py`.

## 9. Open questions

1. Threshold: fixed number or relative to the top score?
2. PPTX speaker notes: include in the chunk text?
3. Chroma vs FAISS (I lean Chroma: stores metadata and filters for you).
4. Does `answer` retrieve once, or may it retry with a rewritten query? (v1: once.)
5. `questions.jsonl` references class file names and pages: gitignore it if it reveals course content.
