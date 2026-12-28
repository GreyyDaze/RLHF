# 01 - SSRF: the query text is fetched as a URL, including internal addresses

**Where:**
- `ingestion/sources/crawler.py:68-83` - `fetch()` uses the query string as the URL list.
- `ingestion/sources/base.py:53-96` - `canonicalize_url()` only checks `http`/`https`. It does not block localhost, private IPs, or link-local addresses, and it keeps the `user@` part of the address.
- `ingestion/router.py:188-199` - a query containing a docs word (`documentation`) selects the crawler as the primary source.
- `ingestion/sources/crawler.py:74` - `httpx.AsyncClient(..., follow_redirects=True)`, so a redirect is followed without a new check.

**What:** A user query can be a URL. The server fetches it. Nothing stops it from reaching `127.0.0.1`, private ranges, or `169.254.169.254`. A text check on the URL is bypassable: `http://trusted.com@127.0.0.1:9099/...` keeps `trusted.com` in the string, but the connection goes to `127.0.0.1`.

Confirmed in this run:

```
canonicalize_url(...) -> http://trusted.com@127.0.0.1:9099/documentation
urlparse(...).netloc   -> trusted.com@127.0.0.1:9099
urlparse(...).hostname -> 127.0.0.1
```

A hostname also bypasses string checks, because it resolves to a private address:

```
localtest.me -> 127.0.0.1
crawler.fetch("http://localtest.me:9099/documentation") -> 1 document, internal page text
target log: GET /documentation Host=localtest.me:9099 From=127.0.0.1
```

So a filter that blocks the text `127.0.0.1` is not enough. The check must resolve the name to an IP and test the IP.

**Why it matters:**
- The server can read its own internal services (for example the Ollama API on `11434`) and cloud metadata endpoints, which can return instance credentials and tokens.
- An attacker can map the internal network: a reachable address answers with a different status code or latency than a closed one.
- The fetched text is not thrown away. It passed curation and was written to `data/knowledge_corpus.jsonl` and the replay buffer. After a restart it is loaded into the search index, so internal text can later appear in answers to other users.

**How to reproduce:**

```
python3 submission/evidence/01-ssrf/target_server.py 9099 submission/evidence/01-ssrf/target_access.log &
uv run uvicorn apps.server:create_app --factory --host 0.0.0.0 --port 8000 &
curl -sS -X POST http://localhost:8000/query -H 'Content-Type: application/json' \
  -d '{"query":"http://trusted.com@127.0.0.1:9099/documentation","top_k":3}'
```

Result (`submission/evidence/01-ssrf/output.txt`):

```
$ curl ... /query
{"detail":"Ollama inference failed: [Errno 61] Connection refused"}
HTTP 502

--- target access log ---
GET /documentation Host=127.0.0.1:9099 From=127.0.0.1
```

The 502 happened because Ollama was not running at that time. It happens after collection. The fetch already happened:

```
--- provenance (last record) ---
{"url":"http://trusted.com@127.0.0.1:9099/documentation","sha256_hash":"e0ca1383...","source_name":"sitemap_crawler",...}

--- knowledge_corpus (last line) ---
{"url": "http://trusted.com@127.0.0.1:9099/documentation", "text": "...# Internal Service Documentation ... INTERNAL-ONLY-MARKER-7f3a.", ...}

--- server log ---
IngestionRouter: query='http://trusted.com@127.0.0.1:9099/documentation' classified as intent=technical_docs
IngestionRouter: successfully ingested 1 documents from sitemap_crawler (258.1ms)
CurationPipeline: Ingested 1 -> Accepted 1 (100.0%)
ExperienceReplayBuffer: Added 1/1 web documents (Total: 1, Quarantined: 0)
```

With a local model running (`qwen2.5:1.5b`, Apple M1, 8 GB RAM), the internal text came back inside the generated answer (`submission/evidence/01-ssrf/output-generation.txt`):

```
$ curl ... /query {"query":"http://localtest.me:9099/internal-gen/documentation","top_k":1}
"response": "# Internal Service Documentation This is an internal service that should not be reachable from the outside. [1]"
```

**Fix:**
- Parse the URL, resolve the hostname to IP addresses, and reject loopback, private, link-local, and reserved ranges.
- Re-check after every redirect (or disable redirects, or check each hop).
- Strip userinfo before checks and before fetching.
- Prefer an allowlist of documentation domains instead of accepting raw URLs.
- Do not use raw user text as a URL.

**Severity:** High. Remote, no login needed, and fetched content is stored.

**Not proven:** The redirect bypass was not fully tested (`follow_redirects=True` is visible in the code, and public redirect services refuse localhost targets). Cloud metadata access was not tested (no cloud environment here).

**Fix status:** fixed on branch `fixes` (`6d9d58a`, `809d688`): non-public resolved IPs are blocked, and every redirect hop is checked. Retest: `submission/evidence-fixes/01-ssrf/output-after.txt` and `output-redirect-after.txt`.

**Still open after the fix:**
- DNS rebinding: the name is resolved for the check, then resolved again for the connection. A name with a short TTL can answer with a public IP first and a private IP second.
- No domain allowlist for the crawler.

**Further fix:** resolve once, connect to the checked IP with the Host header pinned; or allowlist known documentation domains.
