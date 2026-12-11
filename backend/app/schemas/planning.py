from pydantic import BaseModel
from typing import List


class Task(BaseModel):
    name: str
    description: str
    priority: str
    dependencies: List[str] = []


class Phase(BaseModel):
    name: str
    objective: str
    tasks: List[Task]


class PlanningResponse(BaseModel):
    project_name: str
    development_strategy: str
    phases: List[Phase]
    estimated_duration: str