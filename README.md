# GoWaste QA

![API tests](https://github.com/Azkaame/gowaste-qa/actions/workflows/api-tests.yml/badge.svg)

Quality-assurance project for **[GoWaste](https://github.com/Azkaame/mobile-app-GoWaste)**, an organic-waste deposit app (Expo React Native + FastAPI + MongoDB) that connects households with Black Soldier Fly (BSF) maggot farmers.

This repository contains the test plan, test cases, automated API tests, load test, and bug reports for the GoWaste backend.

## Results at a glance
| Area | Result |
|---|---|
| Automated API test cases | **39** (auth, transactions, access control, concurrency, security) |
| First run (2026-12-01) | 32 passed, 7 failed → **6 bug reports** |
| After the fixes (2026-12-28) | **39 passed**, all 6 bugs fixed |
| Load test | 50 users / 60 s, **0 errors**, median **8 ms**, p95 **27 ms** |
| CI | GitHub Actions runs the whole suite against a fresh MongoDB on every push |

## Bugs found
| ID | Title | Severity | Status |
|---|---|---|---|
| [BUG-001](bug-reports/BUG-001.md) | Deposit accepts negative and zero weight | High | Fixed |
| [BUG-003](bug-reports/BUG-003.md) | Any file content accepted as a photo and served as image/jpeg | High (security) | Fixed |
| [BUG-002](bug-reports/BUG-002.md) | Pickup coordinates outside valid range accepted | Medium | Fixed |
| [BUG-004](bug-reports/BUG-004.md) | Data-seeding endpoint callable without authentication | Medium (security) | Fixed |
| [BUG-006](bug-reports/BUG-006.md) | Server accepts a 1-character password | Medium (security) | Fixed |
| [BUG-005](bug-reports/BUG-005.md) | Registration accepts an invalid e-mail format | Low | Fixed |

All six were fixed in the backend in [`f3b726c`](https://github.com/Azkaame/mobile-app-GoWaste/commit/f3b726c). The tests that reproduced them now run as normal regression tests.

A test that reproduces an open bug is marked `xfail(strict=True)`: CI stays green while the bug is open, and turns red the moment the bug is fixed so the marker can be removed.

## What was verified to work
- Role-based access control: citizens cannot change status, breeders cannot create deposits, citizens cannot read other citizens' deposits.
- Status flow `menunggu → diterima → selesai`, and `selesai` is blocked before acceptance.
- **Race condition handling:** 5 breeders accepting the same deposit at the same time → exactly one succeeds, four get `409`.
- Old tokens are invalidated on re-login and logout.
- Login is not vulnerable to a basic NoSQL-injection payload; password hashes are never returned.

## Repository structure
```text
gowaste-qa/
├── docs/test-plan.md              # scope, test types, environment, severity scale
├── test-cases/
│   ├── api-test-cases.md          # 39 automated cases with results (generated)
│   └── manual-mobile.md           # manual cases for the mobile app
├── api-tests/                     # pytest + httpx suite
│   ├── test_auth.py
│   ├── test_transactions.py
│   ├── test_concurrency.py
│   └── test_security.py
├── performance/                   # Locust load test + results
├── bug-reports/                   # BUG-001 … BUG-006 + template
├── reports/api-test-report.html   # latest HTML test report
├── tools/make_test_case_table.py  # regenerates api-test-cases.md from results
└── .github/workflows/api-tests.yml
```

## Run it locally
```bash
# 1. MongoDB
docker run -d --name gowaste-mongo -p 27017:27017 mongo:7

# 2. GoWaste backend (system under test)
git clone https://github.com/Azkaame/mobile-app-GoWaste.git
cd mobile-app-GoWaste/backend
pip install fastapi==0.110.1 uvicorn==0.25.0 motor==3.3.1 python-dotenv aiofiles python-multipart pillow==12.1.0 email-validator==2.3.0
MONGO_URL=mongodb://localhost:27017 DB_NAME=gowaste_qa uvicorn server:app --port 8001

# 3. Tests (new terminal, in this repo)
pip install -r requirements.txt
BASE_URL=http://127.0.0.1:8001/api pytest --html=reports/api-test-report.html --self-contained-html
python tools/make_test_case_table.py        # refresh the results table

# 4. Load test
locust -f performance/locustfile.py --host http://127.0.0.1:8001 --users 50 --spawn-rate 10 --run-time 1m --headless --html performance/report.html
```

## Author
**Mohamad Fawaid Aska** · [GitHub](https://github.com/Azkaame) · [LinkedIn](https://www.linkedin.com/in/mohamad-fawaid-aska-46a504272/)
