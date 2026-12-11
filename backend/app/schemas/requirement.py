from pydantic import BaseModel, Field
from typing import List


class RequirementRequest(BaseModel):
    project: str


class TechnologyStack(BaseModel):
    frontend: str
    backend: str
    database: str
    additional: List[str] = []


class RequirementResponse(BaseModel):
    project_name: str
    overview: str
    functional_requirements: List[str]
    non_functional_requirements: List[str]
    modules: List[str]
    technology_stack: TechnologyStack
    complexity: str