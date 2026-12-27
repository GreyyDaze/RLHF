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
python3 evidence/01-ssrf/target_server.py 9099 evidence/01-ssrf/target_access.log &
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

Raw output (`evidence/03-third/output.txt`):

```
=== parallel: A (slow URL) started, B (fast URL) 1s later ===
B total=7.092837s
A total=8.095003s

=== control: B alone ===
B alone total=0.027733s
```

B's own fetch takes milliseconds, but it waited about 7 seconds behind A. Alone it takes 0.028s. That is roughly 250 times slower.

**Fix:**
- Do the network fetch outside the lock. Lock only the shared writes (index, buffer, corpus file).
- Or use a queue with a bounded number of workers.
- Add a per-IP rate limit and a maximum concurrent collection count (semaphore).
- Keep short timeouts.

**Severity:** Medium. Availability impact, remote, no login, easy to repeat.

**Not proven:** A full outage under many parallel requests was not tested. What is proven is the serialization: one slow request delays the others, and no limit stops repetition.
