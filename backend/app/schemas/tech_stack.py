from pydantic import BaseModel
from typing import List


class TechnologyItem(BaseModel):
    category: str
    technology: str
    purpose: str


class TechStackResponse(BaseModel):
    project_name: str
    technology_stack: List[TechnologyItem]
    architecture_alignment: str