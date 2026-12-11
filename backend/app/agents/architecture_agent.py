
from app.core.structured_output import generate_structured
from app.schemas.requirement import RequirementResponse
from app.schemas.planning import PlanningResponse
from app.schemas.architecture import ArchitectureResponse


SYSTEM_PROMPT = """
You are a senior software architect.

Create a concise software architecture for the given project.

IMPORTANT:
- Return ONLY valid JSON.
- Follow the requested JSON schema exactly.
- Keep every field short.
- Do not include markdown or explanations.
- Use practical technologies.
- Maximum 5 components.
- Maximum 6 database entities.
- Maximum 6 API endpoints.
- Maximum 5 security measures.
"""


def generate_architecture(
    requirements: RequirementResponse,
    plan: PlanningResponse
) -> ArchitectureResponse:

    prompt = f"""
Design a practical architecture for this project.

PROJECT:
{requirements.project_name}

OVERVIEW:
{requirements.overview}

FUNCTIONAL REQUIREMENTS:
{requirements.functional_requirements[:8]}

MODULES:
{requirements.modules[:8]}

DEVELOPMENT STRATEGY:
{plan.development_strategy}

PHASES:
{[phase.name for phase in plan.phases]}

Choose Microservices or Modular Monolith,
whichever is more practical.

Use React, FastAPI, PostgreSQL, Redis and Docker
only when actually required.

Avoid unnecessary complex infrastructure.

Return ONLY valid JSON matching this structure:

{{
    "project_name": "Project name",
    "architecture_pattern": "Architecture pattern",
    "architecture_overview": "Short overview",
    "components": [
        {{
            "name": "Component name",
            "responsibility": "Component responsibility",
            "technology": "Technology used"
        }}
    ],
    "database_entities": [
        {{
            "name": "Entity name",
            "purpose": "Entity purpose",
            "key_fields": ["id", "name"]
        }}
    ],
    "api_endpoints": [
        {{
            "method": "GET",
            "path": "/api/resource",
            "purpose": "Endpoint purpose"
        }}
    ],
    "security_measures": [
        "Authentication",
        "Input validation"
    ],
    "deployment_strategy": "Deployment approach"
}}
"""

    return generate_structured(
        schema=ArchitectureResponse,
        system_prompt=SYSTEM_PROMPT,
        user_prompt=prompt,
        agent_name="Architecture Agent",
        max_tokens=3000
    )
