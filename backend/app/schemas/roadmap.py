from pydantic import BaseModel
from typing import List


class RoadmapMilestone(BaseModel):
    name: str
    objective: str
    duration: str
    deliverables: List[str]
    dependencies: List[str] = []


class RoadmapResponse(BaseModel):
    project_name: str
    milestones: List[RoadmapMilestone]
    total_duration: str