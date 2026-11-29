# Mannat Saini | Engineering journal

**Journal period** 3 August–28 November 2026

**Roll number** 1024240017

**Assigned responsibilities** Python backend, database design, integration, and service boundaries for a possible microservices architecture.

## Prototype journal | August–September 2026

The weekly date ranges follow the team's prototype schedule. The September entries also draw on the dated notes in my development branch. [Prototype schedule](../../assets/vendorflow_team_gantt.png) · [September notes](https://github.com/pchitravanshibe24-droid/VendorFlow/blob/868ef8f/Journal/Mannat_Saini-1024240017.md)

| Date | Work recorded |
| --- | --- |
| 3–9 Aug | Compared project ideas and selected the local commerce problem. The main coordination question was how to take an order when several shops list the same item. |
| 10–16 Aug | Explored language and database options and considered how the system would scale. The proposal identified routing and fulfilment as engineering problems that could be measured. |
| 17–23 Aug | Prepared the proposal presentation and discussed the approach for evaluation. |
| 24–30 Aug | Worked on the entity–relationship model and Gantt chart. Linked project activities to the frontend, backend and integration workstreams. |
| 31 Aug–6 Sep | Worked on connecting the backend and frontend. Checkout needed to carry the new order ID into the routing request so the confirmation screen could display the assigned shop. |
| 7–13 Sep | On 7 September I recorded work on ER diagrams and low-latency backend design. On 10 September I recorded completion of the ER diagrams and preparation for evaluation. On 13 September I recorded the frontend–backend merge work. |

## Integration and release preparation | September–November 2026

- **14 September.** The prototype submission brought together the React interface and Java backend. The integration connected order placement, vendor routing and confirmation. [Prototype submission](https://github.com/pchitravanshibe24-droid/VendorFlow/commit/b11172e)
- **15 November.** The team repository added the class and sequence diagrams. They recorded the planned interactions among checkout, inventory, wallet and delivery operations. [Design milestone](https://github.com/pchitravanshibe24-droid/VendorFlow/commit/3c785c9)
- **28 November.** The evaluation branch organized the reports and diagrams and preserved the Java application as the prototype baseline. [Documentation and prototype snapshot](https://github.com/coughNcode/Vendorflow/compare/0af7f38...f452335)

## Release reference after the journal cutoff | 29 November 2026

My final-release remit covers the Python order service and PostgreSQL data model. The release records below give the implementation and evidence for this area.

- **Service boundaries.** The deployed system packages routing, checkout, fulfilment and wallet operations as modules in one Django application. In a microservices design, checkout would need to coordinate separate inventory and wallet operations. Here a single database transaction can undo both when payment fails. [Order services](../../Code/VendorFlow-Final/market/services.py)
- **Database design.** A product can be sold by multiple stores. Each store–product listing holds its own stock and price. An order line keeps the purchase-time price so that a later inventory edit preserves the customer's receipt. [Data model](../../Code/VendorFlow-Final/market/models.py)
- **Reservation and recovery.** A signed quote binds checkout to the selected products, quantities, store and prices. The service checks the quote again while holding locks. If the store declines, eligible stock can move to another shop at the original receipt price. When candidates run out, the service cancels the order and refunds a wallet payment once. [Concurrency checks](../../Code/VendorFlow-Final/market/test_integrity.py) · [Rerouting tests](../../Code/VendorFlow-Final/market/tests.py)

The last-unit test is the clearest check of this design. Two clients compete for one unit. The observed result is one successful reservation and one debit. The local benchmark also records the chosen shop for each measured order, so assignments can be checked against the expected fixture. [Execution register](../../docs/VendorFlow_Test_Cases.pdf) · [Benchmark samples](../../docs/evaluation/final-benchmark.csv)
