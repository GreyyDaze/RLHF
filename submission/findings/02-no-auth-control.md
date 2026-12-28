# 02 - Control endpoints accept requests with no authentication

**Where:** `apps/server.py:226-314` (`/trigger_learning`, `/models/promote`, `/models/rollback`), with default exposure from `core/config.py:24-25` (`APP_HOST = "0.0.0.0"`, `APP_PORT = 8000`).

**What:** The FastAPI app has no authentication layer. Any client that can reach the port can start training, promote a model, or roll it back. A search for `api_key`, `Depends`, `middleware`, `Authorization`, or `auth` in `apps/` returns no matches.

**Why it matters:**
- `POST /models/rollback` returns the served model to the anchor (version 0).
- `POST /models/promote` can put a different model in front of users.
- `POST /trigger_learning` starts a training job (CPU, disk, and model state).
- `README.md` says these endpoints are for internal orchestration only, and warns not to expose them. But the default host is `0.0.0.0`, which listens on every network interface, not only localhost.

**Interaction with finding 01:** SSRF can reach internal GET routes (this server's `/health`, `/status`). It cannot call these control routes, because the fetcher only sends GET and they are POST. The two findings raise the risk together, but no state change through SSRF was demonstrated.

**How to reproduce:**

```
uv run uvicorn apps.server:create_app --factory --host 0.0.0.0 --port 8000 &
curl -sS http://localhost:8000/health
curl -sS -X POST http://localhost:8000/models/rollback
curl -sS http://localhost:8000/health
```

Raw output (`submission/evidence/02-no-auth/output.txt`):

```
$ curl -sS http://localhost:8000/health
{"status":"healthy","model_version":1,"service":"continual-rag-llm"}
$ curl -sS -X POST http://localhost:8000/models/rollback   # no auth header, no key
{"status":"ROLLED_BACK","model_version":0,"anchor_restored":true}
$ curl -sS http://localhost:8000/health
{"status":"healthy","model_version":0,"service":"continual-rag-llm"}
```

The model version changed from 1 to 0 with no credentials.

**Fix:**
- Add an API key dependency (for example a `Depends(verify_api_key)` on these routes, or middleware for the whole app).
- Change the default bind address to `127.0.0.1`, and require an explicit setting for `0.0.0.0`.
- Optionally require a confirmation value for rollback/promote.

**Severity:** High when the port is reachable (the default binds all interfaces). Medium if deployed only on localhost. Impact: unauthorized control of model state and training.

**Not proven:** I did not test `/trigger_learning` end to end (it starts a long training job), and I did not test `/models/promote` (it needs a trained candidate). The missing auth is shared by all three routes in the same app.

**Fix status:** fixed on branch `fixes` (`d9bc901`): the API key is mandatory on the control routes and on `/query`. Retest: `submission/evidence-fixes/02-auth/output-mandatory-after.txt`.

**Still open after the fix:**
- One shared static key in an environment variable. No per-user keys, rotation, or expiry.
- The key is compared with `!=`, not a constant-time compare.
- `/health`, `/status`, and `/learning/jobs/{id}` stay public. `/status` shows model and buffer state.
- No rate limit.

**Further fix:** per-client keys with rotation, `hmac.compare_digest`, a rate limit, and protect or trim `/status`.
