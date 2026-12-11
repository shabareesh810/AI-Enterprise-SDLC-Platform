
import json
import time

from app.core.llm import llm
from app.schemas.requirement import RequirementResponse
from app.schemas.planning import PlanningResponse


SYSTEM_PROMPT = """
You are an expert software project planner.

Create a practical and concise Agile development plan.

STRICT RULES:
- Return ONLY valid JSON.
- Follow the provided JSON schema exactly.
- Every phase must be a JSON object.
- Every phase must contain name, objective and tasks.
- Every task must contain name, description,
  priority and dependencies.
- Priority must be High or Medium.
- Dependencies must be a list of strings.
- Generate exactly 5 phases.
- Generate exactly 2 tasks per phase.
- Keep descriptions and objectives short.
- Do not include markdown or explanations.
"""


def generate_plan(
    requirements: RequirementResponse
) -> PlanningResponse:

    schema = json.dumps(
        PlanningResponse.model_json_schema(),
        indent=2
    )

    prompt = f"""
Create a development plan for this project.

PROJECT NAME:
{requirements.project_name}

OVERVIEW:
{requirements.overview}

MODULES:
{requirements.modules}

TECHNOLOGY STACK:
{requirements.technology_stack}

COMPLEXITY:
{requirements.complexity}

Use exactly these five phases in order:

1. Planning and Analysis
2. Design
3. Implementation
4. Testing
5. Deployment

Every phase must include an objective.

Return ONLY valid JSON matching this schema:

{schema}

Example of a valid phase:

{{
    "name": "Planning and Analysis",
    "objective": "Define project requirements",
    "tasks": [
        {{
            "name": "Requirements Analysis",
            "description": "Analyze project requirements.",
            "priority": "High",
            "dependencies": []
        }},
        {{
            "name": "Feasibility Study",
            "description": "Evaluate technical feasibility.",
            "priority": "Medium",
            "dependencies": []
        }}
    ]
}}

All five phases must follow this object format.

Do not include unnecessary technologies.
Return only the complete JSON object.
"""

    structured_llm = llm.with_structured_output(
        PlanningResponse,
        method="json_mode"
    ).bind(max_completion_tokens=3000)

    expected_phases = [
        "Planning and Analysis",
        "Design",
        "Implementation",
        "Testing",
        "Deployment"
    ]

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
                raise ValueError("Empty planning response")

            response = PlanningResponse.model_validate(
                response
            )

            phase_names = [
                phase.name for phase in response.phases
            ]

            if phase_names != expected_phases:
                raise ValueError(
                    "Incorrect phase names or order"
                )

            for phase in response.phases:

                if not phase.objective.strip():
                    raise ValueError(
                        f"Missing objective: {phase.name}"
                    )

                if len(phase.tasks) != 2:
                    raise ValueError(
                        f"Incorrect task count: {phase.name}"
                    )

                for task in phase.tasks:
                    if task.priority not in ["High", "Medium"]:
                        raise ValueError(
                            "Invalid task priority"
                        )

            print(
                f"Planner Agent succeeded on attempt {attempt}",
                flush=True
            )

            return response

        except Exception as error:

            last_error = error

            print(
                f"Planner attempt {attempt}/{max_attempts} failed: "
                f"{type(error).__name__}",
                flush=True
            )

            retry_feedback = """
The previous response failed validation.
Return a complete valid JSON object.
Ensure all five phases are objects containing
name, objective and exactly two tasks.
Follow the schema strictly.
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
        f"Planner Agent failed after {max_attempts} attempts: "
        f"{last_error}"
    ) from last_error
