from typing import List

from pydantic import BaseModel


class GeneratedFile(BaseModel):
    path: str
    content: str


class ProjectGenerationResponse(BaseModel):
    project_name: str
    files: List[GeneratedFile]