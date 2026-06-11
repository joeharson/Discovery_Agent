from pydantic import BaseModel, Field
from typing import List

class DataFlow(BaseModel):
    source_system: str = Field(description="System where the data originates.")
    destination_system: str = Field(description="System receiving the data.")
    entity_type: str = Field(description="What data is moving (e.g., 'User Profile', 'Ticket Data').")
    trigger_event: str = Field(description="The event that triggers the flow.")

class IntegrationGap(BaseModel):
    integration_name: str = Field(description="Format: 'SystemA -> SystemB'.")
    status: str = Field(description="Must be 'Available' or 'Missing'.")
    estimated_effort: str = Field(description="Low (Days), Medium (Weeks), High (Months).")
    business_impact_score: int = Field(description="1-100 scale based on frequency, criticality, and bottlenecks.")
    downstream_use_cases_blocked: int = Field(description="Number of use cases blocked if this gap is not closed.")
    priority_ranking: str = Field(description="Critical, High, Medium, or Low.")

class UseCaseMapping(BaseModel):
    use_case_id: str
    systems_involved: List[str]
    data_flows: List[DataFlow]

class DependencyMap(BaseModel):
    statement: str = Field(description="Format: 'Integration X must exist before use case Y can be automated'.")
    blocking_integration: str
    blocked_use_case: str

class Level2Report(BaseModel):
    internal_reasoning: str = Field(description="Chain-of-thought explaining how integrations were mapped and prioritized.")
    mapped_use_cases: List[UseCaseMapping]
    prioritized_integration_gaps: List[IntegrationGap]
    dependency_mapping: List[DependencyMap]