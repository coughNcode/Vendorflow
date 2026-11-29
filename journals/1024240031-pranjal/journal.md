# Pranjal Chitravanshi | Engineering journal

**Journal period** 3 August–28 November 2026

**Roll number** 1024240031

**Assigned responsibilities** Frontend, Python browser-test coverage, test-case documentation and Render deployment.

## Weekly entries

The first six date ranges follow the [prototype schedule](../../assets/vendorflow_team_gantt.png). Individual notes and team milestones appear under their recorded dates.

### Week 1 | 3–9 August

- **3–9 August** — I set up React, Vite and Tailwind CSS. Organized pages and reusable components and prepared the navigation layouts for customer and vendor screens.

### Week 2 | 10–16 August

- **10–16 August** — I built login and registration screens and connected them to shared authentication state. After login, the UI needed the user's role to select the correct dashboard.

### Week 3 | 17–23 August

- **17–23 August** — I worked on browsing and the persistent cart. Adding a product, changing quantity and removing the last item each required a consistent cart count and total.

### Week 4 | 24–30 August

- **24–30 August** — I connected checkout to order creation and the confirmation screen. The returned order ID links the customer's submission to the routing result.

### Week 5 | 31 August–6 September

- **31 August–6 September** — I worked on the vendor dashboard and product-management table, including stock visibility and inventory changes.

### Week 6 | 7–13 September

- **7–13 September** — I refined the administrative screens, responsive layouts and shared components. Checked the main screen transitions ahead of the prototype demonstration.
- **13 September** — I opened my individual journal to record the frontend work.

### Week 7 | 14–20 September

- **14 September** — I added my six-week frontend journal. The team submitted the React prototype with its Java backend on the same day. [Journal update](https://github.com/pchitravanshibe24-droid/VendorFlow/commit/b4cfefa) · [Prototype submission](https://github.com/pchitravanshibe24-droid/VendorFlow/commit/b11172e)

### Week 8 | 21–27 September

The available project records have no dated individual entry for this week.

### Week 9 | 28 September–4 October

The available project records have no dated individual entry for this week.

### Week 10 | 5–11 October

The available project records have no dated individual entry for this week.

### Week 11 | 12–18 October

The available project records have no dated individual entry for this week.

### Week 12 | 19–25 October

The available project records have no dated individual entry for this week.

### Week 13 | 26 October–1 November

The available project records have no dated individual entry for this week.

### Week 14 | 2–8 November

The available project records have no dated individual entry for this week.

### Week 15 | 9–15 November

- **15 November** — The team published the class and sequence diagrams, including the handoff between checkout, inventory and fulfilment. [Design milestone](https://github.com/pchitravanshibe24-droid/VendorFlow/commit/3c785c9)

### Week 16 | 16–22 November

The available project records have no dated individual entry for this week.

### Week 17 | 23–28 November

- **28 November** — The evaluation branch preserved the React frontend and prototype setup guide. My final-release responsibilities covered browser verification and Render deployment. [Prototype snapshot](https://github.com/coughNcode/Vendorflow/commit/f452335)

## Release reference after the journal cutoff | 29 November 2026

Pranjal is credited with deployment for the final release. Render hosts the Django application and its PostgreSQL database. The public smoke test covered account registration, checkout and cancellation. [Render configuration](../../render.yaml) · [Live application](https://vendorflow-p07g.onrender.com)

The final release uses Django templates for the customer, vendor, administrator and delivery portals. My assigned Python work focuses on testing those interfaces from a user's point of view. Two recorded Chromium journeys cover transitions that a backend unit test alone cannot observe. [Portal templates](../../Code/VendorFlow-Final/templates) · [Python browser tests](../../Code/VendorFlow-Final/market/browser_checks.py)

| Test case | What the test follows | Observed result |
| --- | --- | --- |
| VF-F11 | Customer submits a fictional prescription order on a mobile viewport. Staff review the file, the pharmacy confirms, an administrator assigns a rider, and the customer reviews the delivered order. | The four-role browser journey passed through delivery and feedback. |
| VF-F12 | A vendor registers a grocery store. Staff approve it, the vendor lists 17 units at 129.50, and a customer searches for the product. | The store started pending. The listing persisted and the customer's search showed 129.50. |

The test workbook ties each scenario to its preconditions, inputs, steps, expected result, observed result, priority and named automated check. A negative case passes when the application rejects the action and preserves the expected state. For example, submitting an old quote after the price changes leaves the wallet untouched and prompts a fresh quote. [Editable test register](../../docs/VendorFlow_Test_Cases.xlsx) · [Named test results](../../docs/evaluation/final-test-run.txt)

One outstanding frontend metric is the time it takes an already-open order page to show a change. The page polls every 15 seconds. The measured HTTP quote and checkout times cover different operations and cannot establish the one-second live-update target. [Tracking script](../../Code/VendorFlow-Final/static/workspace.js) · [Benchmark scope](../../docs/VendorFlow_Benchmarks.md)
