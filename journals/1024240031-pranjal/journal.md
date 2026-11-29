# Pranjal Chitravanshi | Engineering journal

**Roll number** 1024240031

**Assigned responsibilities** Frontend, Python browser-test coverage, test-case documentation and verification of the customer and vendor journeys.

## Prototype journal | August–September 2026

The dates follow the team's six-week prototype schedule. The entries summarize the frontend development log. [Prototype schedule](../../assets/vendorflow_team_gantt.png) · [React source](../../Code/VendorFlow/frontend/src)

| Date | Work recorded |
| --- | --- |
| 3–9 Aug | Set up React, Vite and Tailwind CSS. Organized pages and reusable components and prepared the navigation layouts for customer and vendor screens. |
| 10–16 Aug | Built login and registration screens and connected them to shared authentication state. After login, the UI needed the user's role to select the correct dashboard. |
| 17–23 Aug | Worked on browsing and the persistent cart. Adding a product, changing quantity and removing the last item each required a consistent cart count and total. |
| 24–30 Aug | Connected checkout to order creation and the confirmation screen. The returned order ID links the customer's submission to the routing result. |
| 31 Aug–6 Sep | Worked on the vendor dashboard and product-management table, including stock visibility and inventory changes. |
| 7–13 Sep | Refined the administrative screens, responsive layouts and shared components. Checked the main screen transitions ahead of the prototype demonstration. |

## Final frontend and verification | 29 November 2026

The final release uses Django templates for the customer, vendor, administrator and delivery portals. My assigned Python work focuses on testing those interfaces from a user's point of view. Two recorded Chromium journeys cover transitions that a backend unit test alone cannot observe. [Portal templates](../../Code/VendorFlow-Final/templates) · [Python browser tests](../../Code/VendorFlow-Final/market/browser_checks.py)

| Test case | What the test follows | Observed result |
| --- | --- | --- |
| VF-F11 | Customer submits a fictional prescription order on a mobile viewport. Staff review the file, the pharmacy confirms, an administrator assigns a rider, and the customer reviews the delivered order. | The four-role browser journey passed through delivery and feedback. |
| VF-F12 | A vendor registers a grocery store. Staff approve it, the vendor lists 17 units at 129.50, and a customer searches for the product. | The store started pending. The listing persisted and the customer's search showed 129.50. |

The test workbook ties each scenario to its preconditions, inputs, steps, expected result, observed result, priority and named automated check. A negative case passes when the application rejects the action and preserves the expected state. For example, submitting an old quote after the price changes leaves the wallet untouched and prompts a fresh quote. [Editable test register](../../docs/VendorFlow_Test_Cases.xlsx) · [Named test results](../../docs/evaluation/final-test-run.txt)

One outstanding frontend metric is the time it takes an already-open order page to show a change. The page polls every 15 seconds. The measured HTTP quote and checkout times cover different operations and cannot establish the one-second live-update target. [Tracking script](../../Code/VendorFlow-Final/static/workspace.js) · [Benchmark scope](../../docs/VendorFlow_Benchmarks.md)
