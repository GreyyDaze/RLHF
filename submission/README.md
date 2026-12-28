# Submission

All the work for the Scanvik hiring task, in one place. This is the `fixes` branch: the reports plus the fixes and their retests.

```
submission/
├── README.md         (this file)
├── worklog.md        (every attempt, with the machine and environment)
├── findings/         01-06 reports, each with a Fix status line
├── evidence/         raw commands and outputs, one folder per finding
└── evidence-fixes/   retest after each fix
```

## Reading order

Top 3 for the form:

1. `findings/01-ssrf-bypass.md` - strongest
2. `findings/06-prompt-injection.md` - most distinctive
3. `findings/03-global-lock-dos.md` - measured

Then:

4. `findings/02-no-auth-control.md` - highest severity, but most common
5. `findings/04-unsafe-torch-load.md`
6. `findings/05-vulnerable-dependencies.md`
7. `worklog.md` - the process

Each report names its evidence files. Start with `commands.txt`, then `output*.txt`.

## Fix status

| Finding | Status | Still open | Retest |
|---|---|---|---|
| 01 SSRF | fixed | DNS rebinding; no domain allowlist | `evidence-fixes/01-ssrf/` |
| 02 no auth | fixed | shared static key; `/status` public; no rate limit | `evidence-fixes/02-auth/` |
| 03 lock | fixed | no cap on parallel fetches; no rate limit | `evidence-fixes/03-lock/` |
| 04 torch.load | fixed | old checkpoints need migration | `evidence-fixes/04-torch-load/` |
| 05 deps | not fixed | package upgrades | - |
| 06 injection | mitigated (partial) | heuristic only; `0.5b` untested | `evidence-fixes/06-injection/` |

Each report has the full details for its row.

Full test suite after the fixes: 233 passed.
