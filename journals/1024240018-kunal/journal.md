# Kunal Thakur | Engineering journal

**Journal period** 3 August–28 November 2026

**Roll number** 1024240018

**Assigned responsibilities** Java and Spring Boot backend, prototype persistence, API integration and routing verification.

## Weekly entries

The first six date ranges follow the [prototype schedule](../../assets/vendorflow_team_gantt.png). Individual notes and team milestones appear under their recorded dates.

### Week 1 | 3–9 August

- **3–9 August** — I learned Java and Spring Boot fundamentals, set up the backend and helped draft the architecture and first schema. Dependency injection and auto-configuration changed how I initialized services.

### Week 2 | 10–16 August

- **10–16 August** — I set up PostgreSQL and pgAdmin and mapped User, Vendor and Product with JPA. Corrected a one-to-one versus one-to-many relationship after inspecting the generated schema.

### Week 3 | 17–23 August

- **17–23 August** — I built registration, login, JWT filtering, BCrypt password handling and vendor onboarding. Correcting the Spring Security filter order allowed valid tokens to reach protected endpoints.

### Week 4 | 24–30 August

- **24–30 August** — I implemented vendor approval, inventory writes and catalogue reads. Used request DTOs and checked that a listing belonged to the vendor editing it. A vendor role grants access to the operation. The service must also check the specific listing's owner.

### Week 5 | 31 August–6 September

- **31 August–6 September** — I implemented Order and OrderItem, order placement and ranked vendor responses. Corrected a degrees-to-radians conversion in the Haversine calculation. [Routing utilities](../../Code/VendorFlow/backend/src/main/java/com/vendorflow/util)

### Week 6 | 7–13 September

- **7–13 September** — I connected placement, routing and confirmation. Prepared seed data for four users, two vendors and seven products and checked the demo flow. Traced seeded login failures to a malformed BCrypt hash and corrected a database naming mismatch.
- **13 September** — I opened my individual journal. The weekly entry covers the backend integration and seed-data checks.

### Week 7 | 14–20 September

- **14 September** — I updated my backend journal on the day the team submitted the integrated prototype. [Journal update](https://github.com/pchitravanshibe24-droid/VendorFlow/commit/88a3abe) · [Prototype submission](https://github.com/pchitravanshibe24-droid/VendorFlow/commit/b11172e)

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

- **28 November** — The evaluation branch preserved the Java source and API setup guide. This recorded the prototype baseline for comparing the two-stage checkout and routing flow with the final version. [Prototype snapshot](https://github.com/coughNcode/Vendorflow/commit/f452335)

## Release reference after the journal cutoff | 29 November 2026

 The final Python release retained the proximity and reliability weights and strengthened eligibility. The Java prototype admitted a vendor with any matching stock. The final release requires enough stock for every basket line before ranking. Keeping both example datasets makes the change in behaviour traceable. [Java ranking](../../Code/VendorFlow/backend/src/main/java/com/vendorflow/util/RoutingUtil.java) · [Final Python ranking](../../Code/VendorFlow-Final/market/routing.py)
