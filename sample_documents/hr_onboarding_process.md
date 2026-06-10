# Standard Operating Procedure: Employee Onboarding

## Phase 1: HR & Identity
When a new hire signs their offer, HR enters their baseline profile into **Workday**. 
Currently, IT receives an automated email from Workday, and an IT admin must manually copy the employee's details to create their master identity profile in **Microsoft Entra ID** (formerly Azure AD). 
* Criticality: High (Blocks all downstream access).
* Note: The lack of direct Workday-to-Entra sync causes a 24-hour delay in onboarding.

## Phase 2: Application Provisioning
Once the Entra ID is active, SSO is enabled. We then manually provision seats in:
1. **Slack** for internal communications.
2. **Zendesk** (only if the user is in the Customer Support department).
3. **Jira** (only if the user is Engineering/Product).