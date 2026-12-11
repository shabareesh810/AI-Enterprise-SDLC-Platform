from pydantic import BaseModel
from typing import List


class Component(BaseModel):
    name: str
    responsibility: str
    technology: str


class DatabaseEntity(BaseModel):
    name: str
    purpose: str
    key_fields: List[str]


class APIEndpoint(BaseModel):
    method: str
    path: str
    purpose: str


class ArchitectureResponse(BaseModel):
    project_name: str
    architecture_pattern: str
    architecture_overview: str
    components: List[Component]
    database_entities: List[DatabaseEntity]
    api_endpoints: List[APIEndpoint]
    security_measures: List[str]
    deployment_strategy: str