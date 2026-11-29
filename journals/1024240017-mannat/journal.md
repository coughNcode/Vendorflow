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

- **28 November** — The evaluation branch organized the reports and diagram folders and archived the Java prototype. My final-release remit covered Python backend integration and the PostgreSQL data model. [Prototype snapshot](https://github.com/coughNcode/Vendorflow/commit/f452335)

## Release reference after the journal cutoff | 29 November 2026

My final-release remit covers the Python order service and PostgreSQL data model. The release records below give the implementation and evidence for this area.

- **Service boundaries.** The deployed system packages routing, checkout, fulfilment and wallet operations as modules in one Django application. In a microservices design, checkout would need to coordinate separate inventory and wallet operations. Here a single database transaction can undo both when payment fails. [Order services](../../Code/VendorFlow-Final/market/services.py)
- **Database design.** A product can be sold by multiple stores. Each store–product listing holds its own stock and price. An order line keeps the purchase-time price so that a later inventory edit preserves the customer's receipt. [Data model](../../Code/VendorFlow-Final/market/models.py)
- **Reservation and recovery.** A signed quote binds checkout to the selected products, quantities, store and prices. The service checks the quote again while holding locks. If the store declines, eligible stock can move to another shop at the original receipt price. When candidates run out, the service cancels the order and refunds a wallet payment once. [Concurrency checks](../../Code/VendorFlow-Final/market/test_integrity.py) · [Rerouting tests](../../Code/VendorFlow-Final/market/tests.py)

The last-unit test is the clearest check of this design. Two clients compete for one unit. The observed result is one successful reservation and one debit. The local benchmark also records the chosen shop for each measured order, so assignments can be checked against the expected fixture. [Execution register](../../docs/VendorFlow_Test_Cases.pdf) · [Benchmark samples](../../docs/evaluation/final-benchmark.csv)
