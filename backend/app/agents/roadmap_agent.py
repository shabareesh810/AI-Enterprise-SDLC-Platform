
import json
import time

from app.core.llm import llm

from app.schemas.requirement import RequirementResponse
from app.schemas.planning import PlanningResponse
from app.schemas.architecture import ArchitectureResponse
from app.schemas.tech_stack import TechStackResponse
from app.schemas.database import DatabaseDesignResponse
from app.schemas.roadmap import RoadmapResponse


SYSTEM_PROMPT = """
You are an expert enterprise software project manager.

Create a practical software implementation roadmap.

STRICT RULES:
- Return ONLY valid JSON.
- Follow the provided JSON schema exactly.
- Generate 6 to 8 milestones.
- Each milestone must contain:
  name, objective, duration, deliverables, dependencies.
- Maximum 3 deliverables per milestone.
- Deliverables must be a list of strings.
- Dependencies must be a list of strings.
- Dependencies must reference earlier milestone names.
- Follow a logical SDLC sequence.
- Use only the selected technologies.
- Include database implementation.
- Keep every field concise.
- Do not include markdown or explanations.
"""


def generate_roadmap(
    requirements: RequirementResponse,
    plan: PlanningResponse,
    architecture: ArchitectureResponse,
    tech_stack: TechStackResponse,
    database_design: DatabaseDesignResponse = None,
) -> RoadmapResponse:

    schema = json.dumps(
        RoadmapResponse.model_json_schema(),
        indent=2
    )

    database_context = (
        json.dumps([
            {
                "entity": entity.name,
                "fields": [
                    field.name
                    for field in entity.fields
                ]
            }
            for entity in database_design.entities
        ])
        if database_design is not None
        else "Use the architecture database entities."
    )

    prompt = f"""
Create a concise implementation roadmap.

PROJECT:
{requirements.project_name}

OVERVIEW:
{requirements.overview}

MODULES:
{requirements.modules[:8]}

DEVELOPMENT STRATEGY:
{plan.development_strategy}

DEVELOPMENT PHASES:
{[phase.name for phase in plan.phases]}

ARCHITECTURE:
{architecture.architecture_pattern}

COMPONENTS:
{json.dumps([
    component.model_dump()
    for component in architecture.components
])}

TECHNOLOGY STACK:
{tech_stack.model_dump_json()}

DATABASE DESIGN:
{database_context}

Recommended milestone sequence:

1. Project Setup
2. Database Implementation
3. Backend Development
4. Frontend Development
5. Integration and Security
6. Testing
7. Deployment
8. Monitoring

Generate only relevant milestones.

Return ONLY valid JSON matching this schema:

{schema}

Example milestone:

{{
    "name": "Project Setup",
    "objective": "Initialize project structure",
    "duration": "1 week",
    "deliverables": [
        "Project repository",
        "Development environment"
    ],
    "dependencies": []
}}

Include project_name, milestones and total_duration.

Keep the response compact.
Return only the complete JSON object.
"""

    structured_llm = llm.with_structured_output(
        RoadmapResponse,
        method="json_mode"
    ).bind(max_completion_tokens=3000)

    max_attempts = 3
    last_error = None
    retry_feedback = ""

    for attempt in range(1, max_attempts + 1):

        try:
            response = structured_llm.invoke(
                [
                    ("system", SYSTEM_PROMPT),
                    ("human", prompt + retry_feedback)
                ]
            )

            if response is None:
                raise ValueError("Empty roadmap response")

            response = RoadmapResponse.model_validate(
                response
            )

            if not 6 <= len(response.milestones) <= 8:
                raise ValueError(
                    "Roadmap must contain 6 to 8 milestones"
                )

            previous_names = set()

            for milestone in response.milestones:

                if milestone.name in previous_names:
                    raise ValueError(
                        "Duplicate milestone name"
                    )

                if len(milestone.deliverables) > 3:
                    raise ValueError(
                        "Too many deliverables"
                    )

                for dependency in milestone.dependencies:
                    if dependency not in previous_names:
                        raise ValueError(
                            f"Invalid dependency: {dependency}"
                        )

                previous_names.add(milestone.name)

            print(
                f"Roadmap Agent succeeded on attempt {attempt}",
                flush=True
            )

            return response

        except Exception as error:

            last_error = error

            print(
                f"Roadmap attempt {attempt}/{max_attempts} failed: "
                f"{type(error).__name__}",
                flush=True
            )

            retry_feedback = f"""
Previous response failed validation.

Error:
{str(error)[:500]}

Generate a shorter valid JSON response.
Use exactly 6 to 8 milestones.
Dependencies must match earlier milestone names.
Follow the JSON schema strictly.
"""

            if attempt < max_attempts:
                status = getattr(
                    error, "status_code", None
                )

                if status == 413:
                    raise RuntimeError(
                        "Agent request exceeds token budget"
                    ) from error

                time.sleep(60 if status == 429 else 2)

    raise RuntimeError(
        f"Roadmap Agent failed after {max_attempts} attempts: "
        f"{last_error}"
    ) from last_error
