# VendorFlow — local commerce, connected

VendorFlow routes a grocery or pharmacy basket to an approved local store that can fill the whole order. Four Django workspaces share the same order record, from the quoted price and prescription decision to the delivery handoff and wallet settlement.

**Present the project.** Open [the offline walkthrough](docs/showcase.html) in a browser and use the arrow keys to follow a completed pharmacy order. Each screenshot comes from a local Chrome run with fictional data. The [evaluation slides](project-report-final/VendorFlow_Final_Presentation.pdf) and [technical report](project-report-final/VendorFlow_Final_Report.pdf) accompany the walkthrough.

## Start on Windows

Install Python 3.12 or 3.13 from https://www.python.org/downloads/ (enable Add Python to PATH). Extract the archive. Double-click `start_demo.bat` and keep its terminal open. It installs dependencies, migrates SQLite, seeds demonstration accounts, checks the application and starts http://127.0.0.1:8000/.

For manual startup (from the project root, in PowerShell):

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py seed_demo
.\.venv\Scripts\python.exe manage.py runserver
```

### Local demo accounts

| Username | Role |
|---|---|
| customer | Customer, 1500 fictional credits |
| vendor | Green Basket grocery vendor |
| vendor2 | Daily Essentials grocery vendor |
| pharmacy | CarePoint Pharmacy |
| admin | Platform administrator |
| rider | Delivery partner |

Local password for all six accounts: `VendorFlowDemo2026!`. Hosted accounts use your privately configured environment passwords instead. These are fictional demo identities, not credentials to real businesses. Do not use real prescriptions, addresses or payments.

### Demonstration scenario

1. Login as `customer`, add two Fresh apples, open basket, enter a fictional delivery address and place an order with demo wallet credits. Open the order and show the ranked candidates, selected store, amount and stock reservation.
2. In another browser profile login as the selected `vendor` (or `vendor2`), open the order and confirm it. Show inventory and median confirmation time.
3. Login as `admin`, open the confirmed order and assign `rider`.
4. Login as `rider`, open the delivery, mark Out for delivery, then Delivered.
5. Return to customer; refresh the order and rate the store. The wallet ledger shows the debit; the vendor ledger shows settlement. Repeat with a cancelled order to show refund and restock.
6. For the pharmacy gate, use a separate basket with Prescription demo item and the fictional PDF `demo/demo_prescription.pdf`. Admin verifies the file before the pharmacy vendor confirms. No actual medical service is provided.
7. Register a new vendor account, show the pending approval, approve it as admin and add a stock listing.

## Verification

Run `verify.bat` on Windows after startup setup, or:

```sh
python -m unittest discover -s tests -v
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py test market -v 2
```

Verified locally on 29 November 2026. All 10 standalone routing tests and all 24 Django tests on PostgreSQL 17 passed. Two Playwright journeys passed in Chrome with SQLite. They covered pharmacy checkout through delivery and review across all four roles, and vendor registration through approved inventory appearing in customer search. The production Django checks, migration-drift check, hashed static asset build and Pages staging also passed. Hosted GitHub Actions, Pages and Render runs remain unverified.

To repeat the browser suite, install requirements-test.txt, run python -m playwright install chromium, then python manage.py test market.browser_checks. CHROMIUM_PATH can point to an installed Chrome executable. The PostgreSQL tests use an isolated test database and need a local database user with permission to create it.
## Deployment

GitHub Actions verifies the app with PostgreSQL 17 and publishes the documentation with GitHub Pages. The Render Blueprint provisions the Django web service and PostgreSQL. Provide a private SECRET_KEY when connecting the Blueprint. The local demo uses fictional data.

## Architecture / boundaries

Django 5.2, Python, Django templates, CSS, JavaScript, relational ORM, session authentication, CSRF, role and ownership checks, atomic transactions, PostgreSQL deployment, Gunicorn/WhiteNoise, CI and Pages workflow. Routing uses Haversine distance and a reliability score after filtering for complete basket availability. Order transitions and wallet/stock changes are transactional. SQLite local mode is not evidence of production concurrency safety.

This is a course/portfolio MVP, not yet an operational pharmacy or payment platform. Real-time status push, actual GPS, external payment, Redis, email, production load testing, independent security review and real vendor validation are not implemented. Shared demo data must remain fictional; review data retention, regulatory compliance, authentication hardening, rate limiting and backup/restore before real users. No unsupported uptime or performance measurements are asserted.

## Evaluation materials

| Deliverable | Location |
| --- | --- |
| Django application | `market/`, `vendorflow/`, `templates/`, `static/` |
| Final report and presentation | [Final deliverables](project-report-final/) |
| Eight design diagrams | [Diagram folders](docs/Diagrams/) |
| Gantt chart | [PDF](docs/VendorFlow_Gantt_Chart.pdf) |
| Test cases | [PDF](docs/VendorFlow_Test_Cases.pdf) |
| Offline showcase | [Walkthrough](docs/showcase.html) |

The team will contribute the proposal, prototype deliverables and individual journals separately.
