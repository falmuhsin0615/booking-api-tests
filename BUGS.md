# Defect report: Restful-Booker API

Found during exploratory and automated testing on 1 December 2026 against
`https://restful-booker.herokuapp.com`. Each defect has a matching test in
[`tests/test_defects.py`](tests/test_defects.py) that asserts the correct behaviour and is marked as an
expected failure until the defect is fixed.

| ID | Summary | Severity | Area |
| --- | --- | --- | --- |
| BUG-01 | Missing required fields crash the server (500) | High | Validation |
| BUG-02 | Checkout date before checkin date is accepted | High | Validation, data integrity |
| BUG-03 | Negative total price is accepted | Medium | Validation |
| BUG-04 | Non-numeric price is silently saved as null | Medium | Validation, data integrity |
| BUG-05 | Wrong credentials return 200 OK, not 401 | Medium | Auth |
| BUG-06 | Successful delete returns 201 Created | Low | HTTP conventions |
| BUG-07 | Deleting an already-deleted booking returns 405 | Low | HTTP conventions |
| BUG-08 | Health check returns 201 Created | Low | HTTP conventions |
| BUG-09 | Create returns 200 OK, not 201 Created | Low | HTTP conventions |

**Severity scale.** High: bad data is stored or the server errors on ordinary input. Medium: wrong
behaviour that clients must work around. Low: breaks HTTP conventions; clients relying on standard status
codes may mishandle the response.

---

## BUG-01: Missing required fields crash the server (500)

**Severity:** High

**Steps**

```bash
curl -i -X POST https://restful-booker.herokuapp.com/booking \
  -H "Content-Type: application/json" -d '{"firstname":"OnlyAName"}'
```

**Expected:** `400 Bad Request` naming the missing fields (`lastname`, `totalprice`, `depositpaid`, `bookingdates`).

**Actual:** `500 Internal Server Error`.

**Impact:** Client apps cannot tell a user mistake from a server outage, so they cannot show a helpful
message. Unhandled input errors also often point to weak input handling elsewhere.

---

## BUG-02: Checkout date before checkin date is accepted

**Severity:** High

**Steps:** `POST /booking` with `"bookingdates": {"checkin": "2027-02-10", "checkout": "2027-02-01"}`.

**Expected:** `400 Bad Request`: checkout must be after checkin.

**Actual:** `200 OK`; the booking is saved with a negative length of stay.

**Impact:** Impossible bookings reach the database and break anything downstream that calculates nights,
prices or room availability.

---

## BUG-03: Negative total price is accepted

**Severity:** Medium

**Steps:** `POST /booking` with `"totalprice": -50`.

**Expected:** `400 Bad Request`: price must be zero or more.

**Actual:** `200 OK`; booking saved with `totalprice: -50`.

**Impact:** Negative prices can flow into invoices and revenue reports.

---

## BUG-04: Non-numeric price is silently saved as null

**Severity:** Medium

**Steps:** `POST /booking` with `"totalprice": "abc"`.

**Expected:** `400 Bad Request`: price must be a number.

**Actual:** `200 OK`; booking saved with `totalprice: null`. The caller is not told its data was dropped.

**Impact:** Silent data loss: a booking exists with no price, and the client believes it sent one.

---

## BUG-05: Wrong credentials return 200 OK instead of 401

**Severity:** Medium

**Steps**

```bash
curl -i -X POST https://restful-booker.herokuapp.com/auth \
  -H "Content-Type: application/json" -d '{"username":"admin","password":"wrong"}'
```

**Expected:** `401 Unauthorized`.

**Actual:** `200 OK` with body `{"reason":"Bad credentials"}`.

**Impact:** Clients that check the status code (the normal approach) treat a failed login as a success and
only fail later, on the first protected call.

---

## BUG-06: Successful delete returns 201 Created

**Severity:** Low

**Steps:** `DELETE /booking/{id}` with a valid token.

**Expected:** `200 OK` or `204 No Content`.

**Actual:** `201 Created`.

---

## BUG-07: Deleting an already-deleted booking returns 405

**Severity:** Low

**Steps:** Delete a booking, then send the same `DELETE /booking/{id}` again.

**Expected:** `404 Not Found`, matching what `GET` returns for that id.

**Actual:** `405 Method Not Allowed`, which wrongly suggests DELETE is not supported.

---

## BUG-08: Health check returns 201 Created

**Severity:** Low

**Steps:** `GET /ping`.

**Expected:** `200 OK`. Some monitoring tools only treat 200 as healthy.

**Actual:** `201 Created`.

---

## BUG-09: Create returns 200 OK instead of 201 Created

**Severity:** Low

**Steps:** `POST /booking` with a valid booking.

**Expected:** `201 Created`, ideally with a `Location` header for the new booking.

**Actual:** `200 OK`.
