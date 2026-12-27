# Worklog

One line per attempt: time, what, result.

## Environment

- Repo: scanvik/RLHF, commit `51727ca482704a05e61800c49892dbaa383f91c0`
- Fork: https://github.com/GreyyDaze/RLHF (public)
- Branch: `findings`
- OS: macOS 26.4.1
- Python: 3.12.14

## Log

- [2026-12-28] forked scanvik/RLHF -> GreyyDaze/RLHF (public), added as `fork` remote, created branch `findings`.
- [2026-12-28] created `findings/` and `evidence/{01-ssrf,02-no-auth,03-third}/` folders.
- [2026-12-28] `uv sync --extra dev` finished.
- [2026-12-28] `uv run pytest -q` -> 233 passed in 109.74s.
- [2026-12-28] started server on 0.0.0.0:8000.
- [2026-12-28] CONFIRMED no-auth: `POST /models/rollback` with no key changed model_version 1 -> 0. Report: `findings/02-no-auth-control.md`, output: `evidence/02-no-auth/output.txt`.
- [2026-12-28] CONFIRMED SSRF: query `http://trusted.com@127.0.0.1:9099/documentation` made the crawler fetch the internal page; it passed curation and was saved to corpus + provenance. Report: `findings/01-ssrf-bypass.md`, output: `evidence/01-ssrf/output.txt`.
- [2026-12-28] note: Ollama is not installed here, so `/query` returns 502 after collection. The SSRF proof does not depend on it.
- [2026-12-28] CONFIRMED serialization/DoS: slow request A took 8.10s; fast request B sent 1s later took 7.09s; B alone took 0.028s. Report: `findings/03-global-lock-dos.md`, output: `evidence/03-third/output.txt`.
- [2026-12-28] cleanup: untracked the runtime corpus file, restored `data/provenance_manifest.jsonl`, added `data/knowledge_corpus.jsonl` to `.gitignore`.
