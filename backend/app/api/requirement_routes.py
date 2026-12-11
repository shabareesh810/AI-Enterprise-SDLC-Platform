from fastapi import APIRouter

from app.agents.requirement_agent import generate_requirements
from app.schemas.requirement import (
    RequirementRequest,
    RequirementResponse
)


router = APIRouter(
    prefix="/requirements",
    tags=["Requirement Agent"]
)


@router.post(
    "/generate",
    response_model=RequirementResponse
)
def generate(req: RequirementRequest):

    return generate_requirements(req.project)