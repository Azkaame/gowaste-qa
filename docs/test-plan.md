# Test Plan — GoWaste

| Item | Detail |
|---|---|
| Product | GoWaste — organic waste deposit app (Expo React Native + FastAPI + MongoDB) |
| Source under test | [Azkaame/mobile-app-GoWaste](https://github.com/Azkaame/mobile-app-GoWaste) (`backend/server.py`) |
| Tester | Mohamad Fawaid Aska |
| Test level | API (system/integration) + basic performance and security checks |

## 1. Objectives
- Verify that the core business flows work: register/login, create a deposit, breeder accepts/rejects/completes.
- Verify access control between the two roles (**masyarakat** = citizen, **pembudidaya** = BSF breeder).
- Verify that concurrent actions on the same deposit cannot produce a double acceptance.
- Find input-validation and security weaknesses early.
- Measure basic response time under load.

## 2. Scope
**In scope**
| Area | Endpoints |
|---|---|
| Auth | `POST /auth/register`, `POST /auth/login`, `POST /auth/logout` |
| Profile | `GET/PUT /users/profile`, `PUT /users/location` |
| Articles | `GET /articles`, `GET /articles/{id}` |
| Transactions | `POST/GET /transactions`, `GET /transactions/pending`, `GET /transactions/breeder`, `GET /transactions/{id}`, `PUT /transactions/{id}/status` |
| Stats | `GET /stats/user` |

**Out of scope (this round)**: mobile UI automation, push notifications, production infrastructure.

## 3. Test types
| Type | How | Where |
|---|---|---|
| Functional (positive & negative) | pytest + httpx | `api-tests/test_auth.py`, `test_transactions.py` |
| Access control | pytest | role checks inside `test_transactions.py` |
| Concurrency / race condition | pytest + threads | `api-tests/test_concurrency.py` |
| Basic security | pytest | `api-tests/test_security.py` |
| Performance (load) | Locust | `performance/locustfile.py` |
| Manual exploratory (mobile app) | test-case sheet | `test-cases/test-cases.md` |

## 4. Environment
- Backend: FastAPI app run locally with `uvicorn server:app --port 8001`.
- Database: MongoDB 7 (Docker container), fresh database per run.
- CI: GitHub Actions spins up MongoDB + backend and runs the API suite on every push.

## 5. Entry / exit criteria
- **Entry**: backend starts and `GET /api/health` returns 200.
- **Exit**: all test cases executed; every failure is either fixed or logged as a bug report with severity.

## 6. Severity scale
| Severity | Meaning |
|---|---|
| Critical | Data loss, security hole that exposes other users, app unusable |
| High | Core flow broken or wrong data saved; no workaround |
| Medium | Wrong behaviour with a workaround, or validation gap |
| Low | Cosmetic, wording, minor inconsistency |

## 7. Deliverables
Test cases, automated test suite, HTML test report (CI artifact), bug reports in `bug-reports/`, load-test report.
