# VendorFlow documentation

VendorFlow helps local grocery stores and pharmacies publish a shared catalogue. The prototype demonstrates store approval, inventory management and customer checkout. At checkout, the system creates an order, then ranks approved stores by distance, matching stock and reliability. [Application and local setup](https://github.com/pchitravanshibe24-droid/VendorFlow/blob/3c785c92e4c41f5aa23b0c15de88e2bdc34dfa07/Code/VendorFlow/README.md)

## Diagrams

The team's design documents include planned features such as delivery coordination and prescription review. The collaboration and deployment diagrams describe the React, Spring Boot and PostgreSQL prototype.

| Diagram | What it shows |
| --- | --- |
| [Class diagram](Diagrams/Class_Diagram_VendorFlow/Class_Diagram_VendorFlow.pdf) | Commerce, fulfilment and finance domain models, with implementation scope notes. |
| [Collaboration diagram](Diagrams/CollaborationDiagram_VendorFlow/CollaborationDiagram_VendorFlow.pdf) | Numbered messages between the cart, order controller, order service, repositories and ranking utility. |
| [Data flow diagram](Diagrams/DataFlowDiagram_VendorFlow/DataFlowDiagram_VendorFlow.pdf) | Movement of data between actors, processes and stores in the proposed platform. |
| [Deployment diagram](Diagrams/DeploymentDiagram_VendorFlow/DeploymentDiagram_VendorFlow.pdf) | Local browser, Vite proxy, Spring Boot API and PostgreSQL connections. |
| [Entity–relationship diagram](Diagrams/VendorFlow_ER_Diagram/VendorFlow_ER_Diagram.pdf) | Conceptual, logical and physical data models. |
| [Swimlane activity diagram](Diagrams/VendorFlow_Swinlane/VendorFlow_Swinlane.pdf) | Customer, platform, vendor and delivery-partner responsibilities in the proposed fulfilment workflow. |
| [Sequence diagram](Diagrams/SequenceDiagram_VendorFlow/SequenceDiagram_VendorFlow.pdf) | Checkout, routing, delivery, onboarding and proposed payment interactions. |
| [Use case diagram](Diagrams/UseCaseDiagram_VendorFlow/UseCaseDiagram_VendorFlow.pdf) | Roles and use cases across the proposed platform. |

## Schedule and test cases

- [Team Gantt chart](VendorFlow_Gantt_Chart.pdf) · [Original image](../assets/vendorflow_team_gantt.png)
- [System test cases](VendorFlow_Test_Cases.pdf) — twelve manual cases with inputs and expected results for account access, vendor approval, inventory, checkout and routing.

## Journals

| Team member | Roll number | Work log |
| --- | --- | --- |
| Mannat Saini | 1024240017 | [Project progress](../journals/1024240017-mannat/journal.md) |
| Kunal Thakur | 1024240018 | [Backend and database](../journals/1024240018-kunal/journal.md) |
| Pranjal Chitravanshi | 1024240031 | [Frontend](../journals/1024240031-pranjal/journal.md) |

## Proposal and reports

| Stage | Documents |
| --- | --- |
| Project proposal | [Proposal](../project-proposal/VendorFlow_Proposal.pdf) · [LaTeX source](../project-proposal/VendorFlow_Proposal.tex) · [Proposal presentation](../project-proposal/VendorFlow_Proposal_ppt.pdf) |
| Prototype | [Original mid-semester report](../project-report-prototype-stage/VendorFlow_Midsemester_Report.pdf) · [Prototype presentation](../project-report-prototype-stage/VendorFlow_Prototype_Presentation.pdf) · [Demonstration companion](../project-report-prototype-stage/VendorFlow_Report_Prototype.pdf) · [Companion LaTeX source](../project-report-prototype-stage/VendorFlow_Report_Prototype.tex) |
| Final report | [Final project report](../project-report-final/VendorFlow_Final_Report.pdf) · [LaTeX source](../project-report-final/VendorFlow_Final_Report.tex) |

The final report works through the two seeded Apple listings and explains how the routing score chooses a shop. It also records the limits of that choice when a basket contains several products.
