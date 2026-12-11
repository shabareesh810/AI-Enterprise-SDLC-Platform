from app.core.structured_output import generate_structured
from app.schemas.requirement import RequirementResponse


SYSTEM_PROMPT = """
You are an expert software requirements analyst.

Analyze the user's software project idea.

Generate:

1. Project name
2. Project overview
3. Functional requirements
4. Non-functional requirements
5. Major modules
6. Suggested technology stack
7. Project complexity

Return the information in the exact structured format requested.
Do not add information outside the requested structure.
"""





def generate_requirements(project_idea: str) -> RequirementResponse:

    return generate_structured(
        schema=RequirementResponse,
        system_prompt=SYSTEM_PROMPT,
        user_prompt=project_idea,
        agent_name="Requirement Agent",
        max_tokens=2500
    )