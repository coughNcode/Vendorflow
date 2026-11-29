# Kunal Thakur | Engineering journal

**Journal period** 3 August–28 November 2026

**Roll number** 1024240018

**Assigned responsibilities** Java and Spring Boot backend, prototype persistence, API integration and routing verification.

## Prototype journal | August–September 2026

Dates map the original six weekly entries to the team's prototype schedule. [Prototype schedule](../../assets/vendorflow_team_gantt.png)

| Date | Work recorded | Debugging or design lesson |
| --- | --- | --- |
| 3–9 Aug | Learned Java and Spring Boot fundamentals, set up the backend and helped draft the architecture and first schema. | Dependency injection and auto-configuration changed how I initialized services. |
| 10–16 Aug | Set up PostgreSQL and pgAdmin and mapped User, Vendor and Product with JPA. | Corrected a one-to-one versus one-to-many relationship after inspecting the generated schema. |
| 17–23 Aug | Built registration, login, JWT filtering, BCrypt password handling and vendor onboarding. | Correcting the Spring Security filter order allowed valid tokens to reach protected endpoints. |
| 24–30 Aug | Implemented vendor approval, inventory writes and catalogue reads. Used request DTOs and checked that a listing belonged to the vendor editing it. | A vendor role grants access to the operation. The service must also check the specific listing's owner. |
| 31 Aug–6 Sep | Implemented Order and OrderItem, order placement and ranked vendor responses. | Corrected a degrees-to-radians conversion in the Haversine calculation. [Routing utilities](../../Code/VendorFlow/backend/src/main/java/com/vendorflow/util) |
| 7–13 Sep | Connected placement, routing and confirmation. Prepared seed data for four users, two vendors and seven products and checked the demo flow. | Traced seeded login failures to a malformed BCrypt hash and corrected a database naming mismatch. |

## Integration and handoff

**14 September 2026.** The team repository recorded the prototype backend and frontend together. A customer checkout used two requests. Placement captured the selected listing's price and quantity. Routing used the returned order ID to rank approved stores and save the assignment. [Prototype submission](https://github.com/pchitravanshibe24-droid/VendorFlow/commit/b11172e) · [Java order service](../../Code/VendorFlow/backend/src/main/java/com/vendorflow/service/OrderService.java)

**15 November 2026.** The team added the class and sequence diagrams. They tied the prototype’s entities and routing calls to the planned fulfilment flow. [Design milestone](https://github.com/pchitravanshibe24-droid/VendorFlow/commit/3c785c9)

**28 November 2026.** The evaluation branch preserved the Java application as the prototype baseline. With the default coordinates and two eligible Apple listings, QuickMart scored 0.7173 and FreshStore scored 0.6070. These values provide a repeatable check for the distance calculation, weight normalization and ordering of candidates. [Prototype setup and API](../../Code/VendorFlow/README.md) · [Executed prototype cases](../../docs/evaluation/prototype/VendorFlow_Test_Cases.pdf)

## Release reference after the journal cutoff | 29 November 2026

 The final Python release retained the proximity and reliability weights and strengthened eligibility. The Java prototype admitted a vendor with any matching stock. The final release requires enough stock for every basket line before ranking. Keeping both example datasets makes the change in behaviour traceable. [Java ranking](../../Code/VendorFlow/backend/src/main/java/com/vendorflow/util/RoutingUtil.java) · [Final Python ranking](../../Code/VendorFlow-Final/market/routing.py)
