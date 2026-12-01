# Load Test Results

| Item | Value |
|---|---|
| Tool | Locust 2.31.8 (`performance/locustfile.py`) |
| Target | GoWaste API `mobile-app-GoWaste@c26f740`, uvicorn single worker, MongoDB 7 in Docker |
| Machine | Windows 11 laptop (local) |
| Load | 50 concurrent citizens, spawn rate 10/s, 60 seconds |
| Date | 2026-12-01 |

## Summary
**1,486 requests, 0 failures, ~25 requests/s. Median 8 ms, 95th percentile 27 ms, max 55 ms.**

| Endpoint | Requests | Median (ms) | p95 (ms) | Max (ms) | Failures |
|---|---|---|---|---|---|
| `GET /api/articles` | 681 | 6 | 10 | 28 | 0 |
| `GET /api/stats/user` | 337 | 17 | 28 | 46 | 0 |
| `GET /api/transactions` | 270 | 9 | 14 | 30 | 0 |
| `POST /api/transactions` | 148 | 9 | 18 | 28 | 0 |
| `POST /api/auth/register` | 50 | 40 | 51 | 55 | 0 |

Full interactive report: [`report.html`](report.html) · raw data: `result_stats.csv`.

## Observations
- `GET /stats/user` is the slowest read (2× the others) because it runs four `count_documents` calls plus an aggregation on every request. Adding indexes on `user_id`, `breeder_id`, and `status` would keep it fast as data grows.
- **Test-environment lesson:** a first run against `http://localhost:8001` showed `register` at ~2.1 s. Measuring with curl showed the API itself answers in ~8 ms; the delay was Windows trying IPv6 (`::1`) before IPv4 when opening each new connection. Using `127.0.0.1` removed it. Not an application bug, but worth knowing before reporting a "slow endpoint".
- This is a local smoke-level load test, not a capacity test of a production server.
