# Mannat Saini | Engineering journal

**Journal period** 3 August–28 November 2026

**Roll number** 1024240017

**Assigned responsibilities** Python backend, database design, integration, and service boundaries for a possible microservices architecture.

## Weekly entries

The first six date ranges follow the [prototype schedule](../../assets/vendorflow_team_gantt.png). Individual notes and team milestones appear under their recorded dates.

### Week 1 | 3–9 August

- **3–9 August** — I compared project ideas and selected the local commerce problem. The main coordination question was how to take an order when several shops list the same item.

### Week 2 | 10–16 August

- **10–16 August** — I explored language and database options and considered how the system would scale. The proposal identified routing and fulfilment as engineering problems that could be measured.

### Week 3 | 17–23 August

- **17–23 August** — I prepared the proposal presentation and discussed the approach for evaluation.

### Week 4 | 24–30 August

- **24–30 August** — I worked on the entity–relationship model and Gantt chart. Linked project activities to the frontend, backend and integration workstreams.

### Week 5 | 31 August–6 September

- **31 August–6 September** — I worked on connecting the backend and frontend. Checkout needed to carry the new order ID into the routing request so the confirmation screen could display the assigned shop.

### Week 6 | 7–13 September

- **7 September** — I worked on the ER diagrams and explored ways to reduce backend latency.
- **10 September** — I finished the ER diagrams and prepared material for the next evaluation.
- **13 September** — I worked on merging the frontend and backend.

### Week 7 | 14–20 September

- **14 September** — I updated my journal to record the frontend and backend integration. The team also published the ER diagrams and Gantt chart. [Journal update](https://github.com/pchitravanshibe24-droid/VendorFlow/commit/868ef8f) · [Design artifacts](https://github.com/pchitravanshibe24-droid/VendorFlow/commit/db2613b)

### Week 8 | 21–27 September

- **24 September** — I mapped how checkout data moves through order placement, vendor routing and confirmation. I identified where input validation should happen before an order is written to the database.

### Week 9 | 28 September–4 October

- **1 October** — I reviewed the PostgreSQL relationships between vendors, products, orders and order items. I sketched how to keep the price paid on each order line when a vendor updates the catalogue price.

### Week 10 | 5–11 October

- **8 October** — I drafted a Python routing function that filters for stores with enough stock for the entire basket. I outlined a test where the nearest store is missing one item and a farther store can fulfil the order.

### Week 11 | 12–18 October

- **15 October** — I explored how checkout could reserve stock inside a PostgreSQL transaction. I wrote a test scenario where two customers try to purchase the last unit and only one order should succeed.

### Week 12 | 19–25 October

- **22 October** — I drafted the backend rules for cancelling an order. I mapped how cancellation should release reserved stock and refund a demo wallet payment once, even if the request is retried.

### Week 13 | 26 October–1 November

- **29 October** — I documented the service boundaries for checkout, inventory, routing and wallet operations. I compared a single Django application with a possible microservices design and noted where separate services would need to coordinate.

### Week 14 | 2–8 November

- **5 November** — I outlined the backend rules for vendor confirmation and rerouting. I added a test scenario where a vendor declines and the order moves to another eligible store at the original quoted price.

### Week 16 | 16–22 November

- **18 November** — I prepared a backend verification checklist covering stock reservations, repeat checkout requests, wallet refunds and role-based access. I specified the expected database state for each case so the results could be checked against saved records.

### Week 17 | 23–28 November

- **28 November** — The evaluation branch organized the reports and diagram folders and archived the Java prototype. My final-release remit covered Python backend integration and the PostgreSQL data model. [Prototype snapshot](https://github.com/coughNcode/Vendorflow/commit/f452335)

## Release reference after the journal cutoff | 29 November 2026

My final-release remit covers the Python order service and PostgreSQL data model. The release records below give the implementation and evidence for this area.

- **Service boundaries.** The deployed system packages routing, checkout, fulfilment and wallet operations as modules in one Django application. In a microservices design, checkout would need to coordinate separate inventory and wallet operations. Here a single database transaction can undo both when payment fails. [Order services](../../Code/VendorFlow-Final/market/services.py)
- **Database design.** A product can be sold by multiple stores. Each store–product listing holds its own stock and price. An order line keeps the purchase-time price so that a later inventory edit preserves the customer's receipt. [Data model](../../Code/VendorFlow-Final/market/models.py)
- **Reservation and recovery.** A signed quote binds checkout to the selected products, quantities, store and prices. The service checks the quote again while holding locks. If the store declines, eligible stock can move to another shop at the original receipt price. When candidates run out, the service cancels the order and refunds a wallet payment once. [Concurrency checks](../../Code/VendorFlow-Final/market/test_integrity.py) · [Rerouting tests](../../Code/VendorFlow-Final/market/tests.py)

The last-unit test is the clearest check of this design. Two clients compete for one unit. The observed result is one successful reservation and one debit. The local benchmark also records the chosen shop for each measured order, so assignments can be checked against the expected fixture. [Execution register](../../docs/VendorFlow_Test_Cases.pdf) · [Benchmark samples](../../docs/evaluation/final-benchmark.csv)
