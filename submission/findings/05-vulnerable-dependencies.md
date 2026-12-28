# 05 - Known vulnerable dependency versions in the lockfile (SCA)

**Where:** `uv.lock` / `pyproject.toml` dependencies.

**What:** `pip-audit` reports **50 known vulnerabilities in 6 packages**. The most relevant:

| Package | Installed | ID | Fixed in |
|---|---|---|---|
| transformers | 5.19.0 | CVE-2026-145808 | 5.25.0 |
| lxml-html-clean | 0.4.5 | CVE-2026-141555 | 0.4.7 |
| certifi | 2026.7.22 | PYSEC-2026-4320 | 2026.10.18 |
| opentelemetry-api | 1.45.1 | CVE-2026-126360 | 1.45.2 |
| setuptools | 84.0.0 | GHSA-xmj3-9gf7-h52w | 84.1.0 |
| filelock | 4.1.0 | many advisories | 4.2.12 / 4.3.0 |

**Why it matters:** these libraries are imported by the app. `transformers` is used by the training worker, `lxml-html-clean` and `certifi` are used while fetching and cleaning web pages. A known CVE in code that handles untrusted input is a real risk. How serious each one is depends on the CVE, and I did not verify each one.

**How to reproduce:**

```
uv export --format requirements-txt --no-hashes > requirements.txt
uvx pip-audit -r requirements.txt
```

Raw output: `submission/evidence/05-sca/output.txt` (summary: `Found 50 known vulnerabilities in 6 packages`).

**Fix:** upgrade the affected packages (`uv lock --upgrade-package transformers`, and so on), then re-run the test suite. Pin a version that is not affected.

**Severity:** Medium. Known vulnerable versions are present. No exploit was written here.

**Not proven:** Whether each CVE can be triggered in this project. That needs a per-CVE analysis of the advisory and the code path.

**Fix status:** not fixed. Package upgrades are still needed.

**Fix plan (not applied):**
1. Upgrade the affected packages:
   `uv lock --upgrade-package transformers --upgrade-package lxml-html-clean --upgrade-package certifi --upgrade-package opentelemetry-api --upgrade-package setuptools --upgrade-package filelock`
   Targets: `transformers >= 5.25.0`, `lxml-html-clean >= 0.4.7`, `certifi >= 2026.10.18`, `opentelemetry-api >= 1.45.2`, `setuptools >= 84.1.0`, `filelock >= 4.3.0`.
2. `uv sync --extra dev`
3. `uv run pytest` - the full 233-test suite.
4. `uvx pip-audit` on the new lockfile to confirm the list shrank.

Risk: `transformers 5.19 -> 5.25` may break the HF worker. The tests must pass before shipping.
