# Tasks

Updated after every session.

## Now: Stage 1 — Setup
- [x] Repo, docs drafts (architecture, rag, mcp)
- [x] Package layout, `.gitignore`
- [x] Python environment (uv, `pyproject.toml`, `uv.lock`)
- [ ] Install Ollama, pull answer + embedding model
- [x] Test corpus: 3 syllabi in `data/test/fall-2026/<class>/` (gitignored)
- [ ] Check instructors' AI policies before loading real lecture material
- [ ] Add `[build-system]` to `pyproject.toml` (hatchling) so `exam_rag` is importable
- [ ] OK to add `pypdf` + `python-pptx` (waiting on yes)
- [ ] Decide `data/test/` vs `data/notes/` root name (or make it a config setting)

## Stage 2 — Ingest and test set
- [ ] Verify the syllabi have a text layer (blank pages -> needs OCR, stage 5)
- [ ] Add `term` to chunk metadata (path: `<term>/<class>/<file>`)
- [ ] Fake fixtures in `tests/fixtures/` (generated, never real course files)
- [ ] Script prints file, page, first 100 chars per page (PDF, PPTX)
- [ ] 10 labeled questions with pages, growing to 30–50

## Stage 3 — Retrieval and scores
- [ ] Embed, store, search
- [ ] recall@k and MRR on the question set

## Stage 4 — Answers with citations
- [ ] Prompt + citations
- [ ] "Not found in your notes" reply

## Stage 5 — Image and handwritten notes
- [ ] 10-note feasibility test: OCR vs vision model
- [ ] Ingest images, keep originals

## Stage 6 — MCP
- [ ] Server with `search_notes`
- [ ] Agent loop
- [ ] Todoist client with approval gates

## Stage 7 — Study materials
- [ ] Study guides and practice questions, each citing sources

## Stage 8 — Experiments and README
- [ ] BM25 hybrid, reranking, contextual notes, HyDE, chunk size
- [ ] README with before/after scores

## Open design questions
- Not-found threshold: fixed or relative to top score?
- PPTX speaker notes in chunk text?
- Chroma vs FAISS
- Agent loop in v1, or stop at the server?
