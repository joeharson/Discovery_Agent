from pydantic import BaseModel, Field
from typing import List, Optional

class SystemInventory(BaseModel):
    name: str = Field(description="The name of the system discovered.")
    category: str = Field(description="The category of the system (e.g., CRM, ERP, HRIS).")
    auth_method: str = Field(description="Authentication method. Output 'Unknown' if not stated.")
    key_entities: List[str] = Field(description="Key data entities managed by the system.")
    business_processes: List[str] = Field(description="Business processes supported by the system.")
    criticality: str = Field(description="Criticality: Low, Medium, High, or Unknown.")
    confidence_score: int = Field(description="95-100 for explicit, 70-90 for inferred, <70 for uncertain.")
    flagged_for_review: bool = Field(description="Must be True if confidence_score is < 70.")
    uncertainty_note: Optional[str] = Field(
        default=None, 
        description="Required if flagged_for_review is True. Explain what was inferred and what evidence is missing."
    )
    source_document: str = Field(description="The filename of the source document.")

class ExtractionResult(BaseModel):
    internal_reasoning: str = Field(
        description="Chain-of-thought: Step-by-step logic explaining how systems were identified and why scores were assigned."
    )
    systems: List[SystemInventory]