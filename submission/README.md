# Submission

All the work for the Scanvik hiring task, in one place.

```
submission/
├── README.md      (this file)
├── worklog.md     (every attempt, with the machine and environment)
├── findings/      01-06 reports
└── evidence/      raw commands and outputs, one folder per finding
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
