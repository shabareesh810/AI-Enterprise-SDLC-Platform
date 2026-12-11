from app.schemas.requirement_coverage import RequirementCoverageContract
from typing import TypedDict, Optional

from app.schemas.requirement import RequirementResponse
from app.schemas.planning import PlanningResponse
from app.schemas.architecture import ArchitectureResponse
from app.schemas.tech_stack import TechStackResponse
from app.schemas.roadmap import RoadmapResponse
from app.schemas.database import DatabaseDesignResponse
from app.schemas.application_spec import ApplicationSpecResponse


class SDLCState(TypedDict, total=False):

    project_idea: str

    coverage_contract: RequirementCoverageContract

    requirements: RequirementResponse

    plan: PlanningResponse

    architecture: ArchitectureResponse

    tech_stack: TechStackResponse

    database_design: DatabaseDesignResponse

    roadmap: RoadmapResponse

    # Generated project information
    application_spec: ApplicationSpecResponse

    generated_project: dict

    mcp_validation: dict