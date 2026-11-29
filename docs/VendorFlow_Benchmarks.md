# VendorFlow final-release benchmarks

On 29 November 2026 the Django application placed **48 of 48** cash-on-delivery orders during a local 60-second run. The receipt showed the expected shop for every order. Each request reserved stock and returned an order ID. Vendor acceptance is a later, human action. [Raw observations](evaluation/final-benchmark.csv)

| Prototype target | Final-application observation | Scope |
| --- | --- | --- |
| Routing ≤ 2 s | p95 72.332 ms and maximum 165.070 ms for 48 quote pages | Includes routing, template rendering and the HTTP response. |
| Vendor match ≥ 90% | 48/48, or 100% | Three predetermined seed scenarios, each repeated 16 times. Field accuracy requires independent real-order labels. |
| Checkout success ≥ 98% | 48/48 placed with readable receipts | Four concurrent clients using separate sessions. |
| API p95 ≤ 300 ms | p95 77.955 ms across 144 measured requests | Django quote, checkout and receipt endpoints. Checkout alone had p95 134.155 ms. |
| Throughput 20 orders/min | 48 placed orders in 60 s | Offered load in 12 bursts of four. Maximum sustainable capacity remains unmeasured. |
| Real-time update delivery ≤ 1 s | Target unmet by the current polling design | A visible order page checks for changes on a 15-second interval. |
| Pilot median placement to vendor confirmation ≤ 60 s | Unmeasured | The browser suite verifies vendor confirmation. A representative pilot needs actual vendor response times. |

## Reproducing the workload

Use a fresh seeded PostgreSQL database, Django 5.2.19, Python 3.12 and two synchronous Gunicorn workers. The measured client and PostgreSQL 16.4 ran on the same Linux host. Four customer sessions signed in before timing. Three warm-up checkouts were excluded. In each five-second interval the clients added one item, loaded a quote, posted the signed quote and read the receipt. The harness measured complete HTTP responses with a monotonic clock, including the checkout redirect response and timing the subsequent receipt separately. Login and basket edits are excluded from the latency distribution. P95 is sorted observation number ceil(0.95 × count).

| Seeded basket | Coordinates | Expected store |
| --- | --- | --- |
| Fresh apples, 1 unit | 30.3500, 76.3700 | Green Basket |
| Fresh apples, 1 unit | 30.3670, 76.3800 | Daily Essentials |
| Bandage, 1 unit | 30.3500, 76.3700 | CarePoint Pharmacy |

The release also passed 10 routing tests, 27 Django tests on PostgreSQL, and two Chromium journeys. Production latency and pilot fulfilment accuracy need separate measurements. [Test run](evaluation/final-test-run.txt) · [Earlier Java prototype benchmarks](evaluation/prototype/VendorFlow_Benchmarks.md)
