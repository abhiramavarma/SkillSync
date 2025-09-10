from pydantic import BaseModel
from typing import List

class Skill(BaseModel):
    name: str
    proficiency: str

class Commitment(BaseModel):
    project_id: str
    allocation_percent: int

class Compliance(BaseModel):
    nda_signed: bool
    geo_restricted: bool

class CostInfo(BaseModel):
    hourly_rate: float
    currency: str

class Resource(BaseModel):
    resource_id: str
    name: str
    role: str
    type: str
    location: str
    timezone: str
    skills: List[Skill]
    capacity_hours_per_week: int
    current_commitments: List[Commitment]
    availability_start_date: str
    compliance: Compliance
    cost_info: CostInfo
