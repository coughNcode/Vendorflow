# VendorFlow benchmark results

On 29 November 2026, the local prototype confirmed 48 of 48 checkouts in a one-minute run. Every assignment matched the expected store for its seeded scenario. The browser checkout was tested separately. [Raw timings and assignments](benchmark-samples.csv) · [Functional test results](functional-results.json)

| Prototype metric | Target | Observed | Interpretation |
| --- | --- | --- | --- |
| Order routing latency | ≤ 2.0 s | p95 107.826 ms, maximum 119.326 ms, 48 calls | All observed route calls met the target. |
| Vendor match accuracy | ≥ 90% | 48/48 expected assignments across three fixtures | Met for the seed scenarios. Field accuracy needs independently labelled real orders. |
| Checkout success rate | ≥ 98% | 48/48 (100%) | Every measured placement returned an order and routing returned confirmed. |
| API p95 response time | ≤ 300 ms | 100.891 ms over 96 HTTP calls | Met for the tested placement and routing endpoints. |
| Concurrent order throughput | 20 orders/min | 48 confirmed in 60 s, four concurrent clients per burst | Met at the offered load. Saturation throughput remains unmeasured. |
| Real-time update delivery | ≤ 1.0 s | Unmeasured | The browser receives confirmation in the routing response. The prototype has no push event or subscriber to time. |

The proposal also defines order-to-confirmation latency. The measured interval from sending placement to receiving the routing response had a median of 123.274 ms, p95 of 167.819 ms and maximum of 215.790 ms. The endpoint returns an algorithmic assignment. Human vendor acceptance is outside this measurement. [Prototype targets, Table 3.2](../../../project-report-prototype-stage/VendorFlow_Midsemester_Report.pdf) · [Proposal](../../../project-proposal/VendorFlow_Proposal.pdf)

## Run conditions

- Application snapshot on the personal repository's branch: `f452335`. OpenJDK 17.0.21.1, Spring Boot 3.2.3 and PostgreSQL 16.4 ran on one Linux host with a two-CPU quota and 8 GiB memory limit. The database used the project's seed SQL. The benchmark called the API over loopback and retained the application's SQL logging.
- Sign in as the seed customer once. Exclude login and three warm-up checkouts, one per fixture. In a 60-second window, submit four concurrent orders every five seconds, for 12 bursts. Each worker places one unit with POST /api/orders and immediately routes the returned order ID. Use each fixture 16 times. The 48 distinct order IDs in the CSV identify the measured requests.
- Time each HTTP call on the client from sending the request through reading the response body. Measure each checkout from before sending placement through decoding the routing response. Compute p95 by sorting the observations and taking rank ceil(0.95 × sample count). Divide confirmed orders by the full one-minute window for throughput.
- These measurements cover a seeded, single-host workload. They exclude internet latency, UI rendering, payment, delivery and long-running reliability.

| Basket | Delivery coordinates | Expected assignment | Reason |
| --- | --- | --- | --- |
| One QuickMart Apple | 28.6200, 77.2100 | QuickMart | QuickMart is nearby and both stores carry Apple. |
| One QuickMart Apple | 28.5355, 77.3910 | FreshStore | The delivery point is at FreshStore, which also has the higher reliability score. |
| One FreshStore Bread | 28.6200, 77.2100 | FreshStore | Only FreshStore has a matching in-stock listing. |
