# VendorFlow — local commerce, connected

VendorFlow routes a grocery or pharmacy basket to an approved local store that can fill the whole order. Four Django workspaces share the same order record, from the quoted price and prescription decision to the delivery handoff and wallet settlement.

**Present the project.** Open [the offline walkthrough](../../docs/showcase.html) in a browser and use the arrow keys to follow a completed pharmacy order. Each screenshot comes from a local Chrome run with fictional data. The [evaluation slides](../../project-report-final/VendorFlow_Final_Presentation.pdf) and [technical report](../../project-report-final/VendorFlow_Final_Report.pdf) accompany the walkthrough.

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
| rider, rider2 | Delivery partners |

Local password for the seeded accounts: `VendorFlowDemo2026!`. Hosted accounts use your privately configured environment passwords instead. These are fictional demo identities, not credentials to real businesses. Do not use real prescriptions, addresses or payments.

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

The Django suite exercises stock reservation under concurrency, wallet settlement, prescription review, vendor rerouting and courier retries. Set CHROMIUM_PATH to a local Chromium executable or install Chromium with Playwright for the browser journeys. See the [evaluation register](../../docs/VendorFlow_Test_Cases.xlsx) for run evidence.

## Render demonstration

The repository Blueprint starts the Django site, runs migrations, seeds the demo and processes expired offers. Render generates separate private passwords for the hosted demo accounts. The presenter can retrieve DEMO_PASSWORD and ADMIN_DEMO_PASSWORD from the service's Environment tab. Visitors can register their own customer and check out using cash on delivery.

An eligible store has ten minutes to accept after prescription clearance. Declining or timing out releases its reservation, lowers its reliability by 0.1, and reroutes the whole basket at the original quoted price. Exhausting candidates cancels and refunds the order. A courier can accept, decline or collect an offer. A decline or timeout offers the delivery to the next active partner. Staff can assign a partner when the queue is exhausted. An active browser order page checks for updates every 15 seconds.

The wallet supports fictional credits. To use an external test gateway, configure STRIPE_TEST_KEY and STRIPE_WEBHOOK_SECRET on Render, and register the HTTPS endpoint /wallet/gateway/webhook/ with Stripe in test mode for checkout.session.completed and checkout.session.async_payment_succeeded. A signed, paid test event credits the matching wallet once. The demo credit form works independently. Real-money processing is outside this evaluation.

## Evaluation records

[Documentation and journals](../../docs/index.md) · [Final report and slides](../../project-report-final/) · [Mid-semester prototype](../VendorFlow/README.md)
