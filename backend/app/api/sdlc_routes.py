
import logging
import re

from pathlib import Path

from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

from app.graph.workflow import build_workflow
from app.mcp.approval import is_approved
from app.mcp.validation_policy import validation_passed


logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/sdlc",
    tags=["SDLC Workflow"]
)

BASE_DIR = (
    Path(__file__).resolve().parents[2]
    / "generated_projects"
).resolve()


class SDLCRequest(BaseModel):

    project_idea: str = Field(
        min_length=3,
        max_length=10000
    )


@router.post("/generate")
def generate_sdlc(request: SDLCRequest):

    project_idea = request.project_idea.strip()

    if len(project_idea) < 3:
        raise HTTPException(
            status_code=422,
            detail="Please enter a valid project idea"
        )

    try:

        workflow = build_workflow()

        result = workflow.invoke({
            "project_idea": project_idea
        })

        mcp_validation = result.get(
            "mcp_validation", {}
        )

        if not validation_passed(mcp_validation):
            raise RuntimeError(
                "Project did not pass MCP validation"
            )

        generated_project = result.get(
            "generated_project", {}
        )

        project_name = generated_project.get(
            "project_name"
        )

        if not project_name:
            raise RuntimeError(
                "Project generation failed"
            )

        zip_path = Path(
            generated_project["zip_path"]
        ).resolve()

        expected_path = (
            BASE_DIR / f"{project_name}.zip"
        ).resolve()

        if (
            zip_path != expected_path
            or not zip_path.is_file()
        ):
            raise RuntimeError(
                "Generated ZIP file is missing"
            )

        if not is_approved(project_name):
            raise RuntimeError(
                "Generated archive approval is missing or invalid"
            )

        return {
            "status": "success",
            "project_idea": project_idea,

            "requirements": result.get(
                "requirements"
            ),

            "plan": result.get("plan"),

            "architecture": result.get(
                "architecture"
            ),

            "tech_stack": result.get(
                "tech_stack"
            ),

            "database_design": result.get(
                "database_design"
            ),

            "roadmap": result.get("roadmap"),

            "application_spec": result.get("application_spec"),

            "mcp_validation": mcp_validation,

            "generated_project": {
                "project_name": project_name,
                "file_count": generated_project.get(
                    "file_count", 0
                ),
                "zip_size": zip_path.stat().st_size,
                "generation_type": generated_project.get(
                    "generation_type",
                    "functional_business_application"
                ),
                "operation_count": generated_project.get(
                    "operation_count",
                    0
                )
            },

            "download_url": (
                f"/sdlc/download/{project_name}"
            )
        }

    except Exception:

        logger.exception("SDLC generation failed")

        raise HTTPException(
            status_code=500,
            detail=(
                "Project generation failed. "
                "Check backend logs."
            )
        )


@router.get("/download/{project_name}")
def download_project(project_name: str):

    if not re.fullmatch(
        r"[A-Za-z0-9_-]+", project_name
    ):
        raise HTTPException(
            status_code=400,
            detail="Invalid project name"
        )

    zip_path = (
        BASE_DIR / f"{project_name}.zip"
    ).resolve()

    if zip_path.parent != BASE_DIR:
        raise HTTPException(
            status_code=400,
            detail="Invalid download path"
        )

    if not zip_path.is_file():
        raise HTTPException(
            status_code=404,
            detail="Generated project ZIP not found"
        )

    if not is_approved(project_name):

        raise HTTPException(
            status_code=403,
            detail=(
                "Project ZIP has not passed MCP validation "
                "or has changed since approval."
            )
        )

    return FileResponse(
        path=zip_path,
        media_type="application/zip",
        filename=f"{project_name}.zip"
    )
