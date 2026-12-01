# Booking API tests

Automated API tests and a defect report for [Restful-Booker](https://restful-booker.herokuapp.com/apidoc), a
public hotel-booking API made for test practice.

| What | Detail |
| --- | --- |
| Stack | Python 3.12, pytest, requests, jsonschema, GitHub Actions |
| Coverage | 32 tests: health, auth, create / read / update / patch / delete, filters, access control, JSON schema contracts, response time |
| Result | 23 passing checks and **9 defects found**, each documented in [BUGS.md](BUGS.md) with a test that guards the fix |
| Run time | About 20 seconds |
| Report | `reports/api-test-report.html` |

## Defects found

| ID | Summary | Severity |
| --- | --- | --- |
| BUG-01 | Missing required fields crash the server (500) | High |
| BUG-02 | Checkout date before checkin date is accepted | High |
| BUG-03 | Negative total price is accepted | Medium |
| BUG-04 | Non-numeric price is silently saved as null | Medium |
| BUG-05 | Wrong credentials return 200 OK, not 401 | Medium |
| BUG-06 to 09 | Status codes that break HTTP conventions (delete, ping, create) | Low |

Full steps, expected and actual results, and impact are in [BUGS.md](BUGS.md).

## What is tested

| Area | Checks |
| --- | --- |
| Health and auth | API up, token issued, wrong password gives no token, fresh token per login |
| Bookings | Create echoes the payload, read returns saved data, optional field, full update (token and basic auth), partial update keeps other fields, delete then 404 |
| Access control | Update, patch and delete refused without auth or with a fake token, and the booking is left unchanged |
| Search | Filter by name finds the booking; unknown name returns an empty list |
| Contract | Responses validated against JSON schemas in `schemas/`; content type |
| Performance | Single booking read under 3 seconds (`MAX_RESPONSE_SECONDS`) |

## Run it

```bash
python -m venv .venv
.venv\Scripts\activate            # macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python -m pytest                  # everything
python -m pytest -m smoke         # core happy paths
python -m pytest -m contract      # schema checks only
python -m pytest -m defect        # known defects only
```

## Design choices

- **One client class** (`api/client.py`): tests never build URLs or headers themselves.
- **Self-cleaning data**: every booking a test creates is deleted afterwards, with unique names so runs never collide.
- **Defects as tests**: each known bug is a test of the *correct* behaviour, marked `xfail(strict=True)`.
  The build stays green while the bug exists; when it is fixed the test passes unexpectedly, the build goes red,
  and the marker is removed so the fix stays protected.
- **Contract tests** catch renamed fields, wrong types and extra properties before client apps do.
- **Configurable**: base URL, credentials, timeout and speed limit come from environment variables
  (`API_BASE_URL`, `API_USERNAME`, `API_PASSWORD`, `API_TIMEOUT`, `MAX_RESPONSE_SECONDS`).
