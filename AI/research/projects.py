from pydantic import BaseModel
from typing import List, Optional

class Milestone(BaseModel):
    name: str
    due_date: str  # Use ISO format: YYYY-MM-DD

class StaffingNeed(BaseModel):
    role: str
    skill: str
    count: int
    seniority: str

class Constraints(BaseModel):
    priority: str
    budget_cap: Optional[float] = None
    nda_required: Optional[bool] = False
    geo_restriction: Optional[str] = None

class Project(BaseModel):
    project_id: str
    name: str
    client_type: Optional[str] = "Internal"
    start_date: str
    end_date: str
    milestones: List[Milestone]
    staffing_needs: List[StaffingNeed]
    constraints: Constraints
    assigned_resources: Optional[List[dict]] = []  # List of recommended/assigned resources
