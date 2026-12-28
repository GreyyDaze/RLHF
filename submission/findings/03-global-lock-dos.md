# 03 - One slow query blocks every other user (global ingestion lock, no rate limit)

**Where:**
- `apps/live_knowledge.py:41` - one global lock: `self._lock = asyncio.Lock()`.
- `apps/live_knowledge.py:73` - `async with self._lock:` wraps the whole collection.
- `apps/live_knowledge.py:74-77` - the network fetch runs inside the lock.
- `apps/server.py:183` - every `/query` request calls `collect_and_index` before answering.
- No per-user or per-IP limit exists on the endpoint.

**What:** All requests share one lock for the entire web collection. The collection includes outbound HTTP with timeouts: the router waits up to 15s, the crawler 10s, and DuckDuckGo retries with backoff. While one request is fetching, every other request waits.

**Why it matters:** One user can delay all other users. Repeating the request keeps the queue full, so parallel requests, connections, and timeouts pile up. No login is needed.

**Interaction with finding 01:** a slow internal URL can be chosen on purpose (SSRF), so the delay is controllable by the attacker.

**How to reproduce:**

```
python3 submission/evidence/01-ssrf/target_server.py 9099 submission/evidence/01-ssrf/target_access.log &
uv run uvicorn apps.server:create_app --factory --host 0.0.0.0 --port 8000 &

# A: URL whose fetch takes 8s
curl ... -d '{"query":"http://127.0.0.1:9099/slow/documentation"}' &
sleep 1
# B: URL whose fetch is fast, sent 1s later
curl ... -d '{"query":"http://127.0.0.1:9099/fast/documentation"}'
wait
# control: B alone
curl ... -d '{"query":"http://127.0.0.1:9099/fast2/documentation"}'
```

Raw output (`submission/evidence/03-third/output.txt`):

```
=== parallel: A (slow URL) started, B (fast URL) 1s later ===
B total=7.092837s
A total=8.095003s

=== control: B alone ===
B alone total=0.027733s
```

B's own fetch takes milliseconds, but it waited about 7 seconds behind A. Alone it takes 0.028s. That is roughly 250 times slower.

A second run with **10 parallel requests**, each fetching an 8s URL (`submission/evidence/03-third/output-load.txt`):

```
req 2: 8.1s    req 8: 16.1s   req 9: 24.2s   req 5: 32.2s   req 3: 40.3s
req 7: 48.4s   req 6: 56.4s   req 1: 64.4s   req 4: 72.5s   req 10: 80.5s
```

The times are exactly 8s, 16s, 24s ... 80s. Each request waits for all the ones before it. The last one waits ten times longer than one fetch.

(An earlier run was discarded: the test page was too short, so the router fell back to DuckDuckGo and added 23s per request. Saved as `output-load-attempt1-ddg-fallback.txt`.)

**Fix:**
- Do the network fetch outside the lock. Lock only the shared writes (index, buffer, corpus file).
- Or use a queue with a bounded number of workers.
- Add a per-IP rate limit and a maximum concurrent collection count (semaphore).
- Keep short timeouts.

**Severity:** Medium. Availability impact, remote, no login, easy to repeat.

**Not proven:** A full outage under many parallel requests was not tested. What is proven is the serialization and the linear queue growth: with 10 requests, the last waited ~80s.

**Fix status:** fixed on branch `fixes` (`6d316ec`): the network fetch runs outside the lock. Retest: 10 parallel requests at ~8.4s each (`submission/evidence-fixes/03-lock/output-after.txt`).

**Still open after the fix:**
- No cap on parallel fetches. Many concurrent requests can exhaust memory or connections.
- No per-client rate limit.

**Further fix:** an `asyncio.Semaphore` around the fetch, and a per-IP limit.
