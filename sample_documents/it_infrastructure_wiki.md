# Internal IT Systems - Core Infrastructure

## Customer Relationship Management
Our primary system of record for all customer interactions and deal tracking is **Salesforce**. 
- **Authentication**: All employees must authenticate via Okta SSO.
- **Key Entities Managed**: Accounts, Contacts, Opportunities.
- **Criticality**: High. If this goes down, the sales floor halts.

## Enterprise Resource Planning
For all financial processes, including invoicing, ledger management, and vendor payments, we rely on **NetSuite**.
- **Authentication**: SAML 2.0 integration.
- **Key Entities Managed**: Invoices, Purchase Orders, Vendor Records.
- **Criticality**: High. Required for month-end close and daily billing.