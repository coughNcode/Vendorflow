*This is a reconstructed journal draft based on your frontend and backend responsibilities. The dates are proposed allocations within your requested period. Adjust them to match your actual work before submitting.*

# Individual Project Journal — VendorFlow

**Name** — Kunal Thakur  
**Roll number** — 1024240018  
**Project** — VendorFlow  
**Responsibilities** — Frontend and backend application development  
**Period** — 3 August–28 November 2026

### 3 August 2026

I studied the project requirements and identified the application workflows for customers, vendors, administrators and delivery partners. I discussed the team’s division of responsibilities and took ownership of the frontend and backend application development.

### 10 August 2026

I broke the requirements into smaller features, including authentication, product browsing, inventory management, checkout and order processing. I outlined how users would move between pages and which actions each role should be able to perform.

### 17 August 2026

I planned the application structure and the interaction between Django views, templates and business logic. I coordinated with the teammate responsible for APIs and the database to align the application’s data requirements with their work.

### 24 August 2026

I worked on the initial page structure for registration, login and the four role-specific workspaces. I focused on clear navigation and consistent page layouts so users could find their primary actions quickly.

### 31 August 2026

I developed the authentication workflow using Django’s authentication system. I worked on registration, login, logout and session handling, together with role checks that direct users to the appropriate workspace.

### 7 September 2026

I developed the customer catalogue interface, including product information, category filtering and search. I connected the catalogue to the backend so that available products could be displayed from approved stores.

### 14 September 2026

I implemented basket operations, including adding products, changing quantities and removing items. I worked on input validation and session-based basket storage so customers could continue shopping before checking out.

### 21 September 2026

I worked on the vendor workspace for viewing and managing inventory. I developed forms for stock quantities and prices, and added backend checks to restrict inventory changes to the owning vendor.

### 28 September 2026

I developed the order-routing logic around complete basket availability, store approval, distance and reliability. I worked on displaying the selected store and the routing decision so the customer could understand how the order was matched.

### 5 October 2026

I implemented the checkout workflow and order creation logic. I coordinated with the database teammate on transaction requirements for reserving inventory, recording order lines and preserving the price charged at checkout.

### 12 October 2026

I developed the prescription workflow for pharmacy products. I added the upload interface, file validation and the administrator’s review controls, together with the backend gate requiring verification before vendor confirmation.

### 19 October 2026

I implemented the order lifecycle across the vendor, administrator and delivery partner workspaces. I worked on confirmation, delivery assignment, collection and delivery actions, with checks for the permitted role and current order state.

### 26 October 2026

I worked on wallet accounting within the application, including order debits, cancellation refunds and vendor settlement. I connected transaction records to the relevant orders and developed the wallet activity interface.

### 2 November 2026

I developed the order history, activity timeline and dashboard summaries. I also worked on customer reviews and the use of review ratings in store reliability, while keeping dashboard information scoped to each user’s role.

### 9 November 2026

I refined the frontend across the landing page, authentication screens and all four workspaces. I improved typography, spacing, status indicators and form layouts, with attention to usability on smaller screens.

### 16 November 2026

I reviewed backend validation and access control across the application. I focused on preventing users from accessing another customer’s order, editing another vendor’s inventory or updating a delivery assigned to someone else.

### 23 November 2026

I worked on checkout consistency and recovery from repeated requests. I addressed the need to review changed prices before ordering, prevent duplicate stock reservations and wallet debits, and protect inventory from updates submitted through stale forms.

### 28 November 2026

I reviewed the frontend and backend together against the planned demonstration workflow. I prepared the application handoff for the teammate responsible for deployment and coordinated the implementation details needed for the final diagrams and presentation. I identified authentication, routing, prescription review, wallet accounting and delivery transitions as the main workflows requiring final verification.

### Reflection

My contribution focused on connecting the user interface to the application’s business rules. Developing four portals helped me understand how the same order must remain consistent across different users and stages. I also gained experience with Django authentication, validation, transaction handling and responsive interface design, while coordinating with teammates responsible for APIs, database work, documentation and deployment.
