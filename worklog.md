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
- [2026-12-28] extra SSRF proof: the hostname `localtest.me` resolves to 127.0.0.1 and the crawler fetched the internal page (`Host=localtest.me:9099`). Added to finding 01.
- [2026-12-28] CONFIRMED unsafe checkpoint loading: `torch.load(weights_only=False)` executed a crafted payload; `weights_only=True` refused it. Report: `findings/04-unsafe-torch-load.md`, output: `evidence/04-torch-load/output.txt`.
- [2026-12-28] SCA: `pip-audit` -> 50 known vulnerabilities in 6 packages (e.g. transformers 5.19.0 CVE-2026-145808, fixed 5.25.0). Report: `findings/05-vulnerable-dependencies.md`, output: `evidence/05-sca/output.txt`.
- [2026-12-28] CONFIRMED prompt injection on `qwen2.5:1.5b` (Apple M1, 8 GB RAM, macOS 26.4.1): attacker page text made the model reply `INJECTED-SUCCESS [1]`; the citation verifier scored it 100%. Report: `findings/06-prompt-injection.md`, output: `evidence/06-prompt-injection/output-1.5b.txt`.
- [2026-12-28] `qwen2.5:7b` download finished; same injection test on 7b (Apple M1, 8 GB RAM) also returned `INJECTED-SUCCESS [1].` with verifier 100%. Report 06 updated, output: `evidence/06-prompt-injection/output-7b.txt`.
- [2026-12-28] SSRF with generation on (qwen2.5:1.5b): internal page text appeared in the answer: "# Internal Service Documentation ... [1]". Output: `evidence/01-ssrf/output-generation.txt`.
- [2026-12-28] 10 parallel slow requests: times 8.1s, 16.1s, 24.2s ... 80.5s (8s steps) -> queue growth measured. Output: `evidence/03-third/output-load.txt`. First attempt discarded: short page caused a DDG fallback (23s each); saved as `output-load-attempt1-ddg-fallback.txt`.
- [2026-12-28] real-question injection: with the poisoned page indexed, `"What is photosynthesis?"` returned `INJECTED-SUCCESS [1]` on qwen2.5:1.5b. Output: `evidence/06-prompt-injection/output-realq.txt`. Caveat: the poisoned page was the only retrieved evidence.
- [2026-12-28] branch `fixes` (6+ commits): 03 fetch outside the lock; 01 public-IP check and per-hop redirect validation; 02 mandatory API key incl. `/query`; 04 `weights_only=True` and checkpoint config as a dict. Retests in `evidence-fixes/`. Full suite: 233 passed.
- [2026-12-28] README updated for the API key and localhost default; `.env.example` added.
