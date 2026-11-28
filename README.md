# VendorFlow

VendorFlow is a local marketplace prototype for grocery stores and pharmacies. Vendors publish products and maintain stock, administrators review store applications, and customers browse the catalogue and place orders. At checkout, the app ranks approved stores by distance, matching stock and reliability, then shows the selected store and the other candidates.

## Application

The [Spring Boot backend](Code/VendorFlow/backend) handles authentication, inventory, orders and vendor routing. It uses PostgreSQL for storage. The [React frontend](Code/VendorFlow/frontend) provides the customer, vendor and administrator screens.

To run the prototype locally, create the PostgreSQL database, start the API with Maven, then start the Vite development server. The [application setup guide](Code/VendorFlow/README.md) includes prerequisites, commands and demo accounts for all three roles.

## Project documentation

The [documentation index](docs/index.md) links the design diagrams, Gantt chart, manual test cases, team journals, proposal and project reports.

The [Code folder](Code) is a snapshot of the [team repository at commit 3c785c9](https://github.com/pchitravanshibe24-droid/VendorFlow/tree/3c785c92e4c41f5aa23b0c15de88e2bdc34dfa07/Code).
