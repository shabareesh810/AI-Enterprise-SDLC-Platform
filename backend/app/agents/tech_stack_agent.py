from app.core.structured_output import generate_structured
from app.rag.retriever import get_retriever

from app.schemas.requirement import RequirementResponse
from app.schemas.planning import PlanningResponse
from app.schemas.architecture import ArchitectureResponse
from app.schemas.tech_stack import TechStackResponse


SYSTEM_PROMPT = """
You are an expert enterprise technology architect.

Select a practical technology stack for the software project.

You must return ONLY valid JSON matching this exact structure:

{
  "project_name": "string",
  "technology_stack": [
    {
      "category": "string",
      "technology": "string",
      "purpose": "string"
    }
  ],
  "architecture_alignment": "string"
}

Rules:
- Keep the technology stack concise.
- Select technologies based on the actual requirements.
- Follow the provided architecture.
- Do not introduce unnecessary technologies.
- Use enterprise knowledge when relevant.
- Every technology item MUST contain category, technology and purpose.
- Do not return markdown.
- Do not return explanations outside the JSON.
"""


def generate_tech_stack(
    requirements: RequirementResponse,
    plan: PlanningResponse,
    architecture: ArchitectureResponse
) -> TechStackResponse:

    # =========================================================
    # RAG
    # =========================================================

    try:
        retriever = get_retriever()

        rag_query = f"""
        Enterprise-approved technology standards for:

        Project:
        {requirements.project_name}

        Requirements:
        {requirements.overview}

        Architecture:
        {architecture.architecture_pattern}

        Architecture Overview:
        {architecture.architecture_overview}
        """

        documents = retriever.invoke(rag_query)

    except Exception as e:
        print(f"RAG retrieval failed: {e}")
        documents = []

    # =========================================================
    # RETRIEVED CONTEXT
    # =========================================================

    retrieved_context = ""

    for i, document in enumerate(documents[:3], start=1):

        source = document.metadata.get(
            "source",
            "Unknown"
        )

        retrieved_context += f"""
Enterprise Knowledge {i}
Source: {source}
Content:
{document.page_content[:1200]}
"""

    if not retrieved_context:

        retrieved_context = """
No enterprise knowledge was retrieved.
Use reasonable engineering choices.
"""

    # =========================================================
    # BUILD PROJECT CONTEXT
    # =========================================================

    prompt = f"""
Create the final technology stack for this project.

PROJECT
-------
Name:
{requirements.project_name}

Overview:
{requirements.overview}

Modules:
{requirements.modules}

Existing Technology Stack:
{requirements.technology_stack}

Complexity:
{requirements.complexity}


DEVELOPMENT PLAN
----------------
Strategy:
{plan.development_strategy}

Estimated Duration:
{plan.estimated_duration}


ARCHITECTURE
------------
Pattern:
{architecture.architecture_pattern}

Overview:
{architecture.architecture_overview}

Components:
{[
    {
        "name": component.name,
        "responsibility": component.responsibility,
        "technology": component.technology
    }
    for component in architecture.components
]}

Deployment:
{architecture.deployment_strategy}

Security:
{architecture.security_measures}


ENTERPRISE TECHNOLOGY KNOWLEDGE
-------------------------------
{retrieved_context}


REQUIRED TECHNOLOGY CATEGORIES
------------------------------
Choose only what is actually needed.

Possible categories:
- Backend
- Frontend
- Database
- Caching
- Authentication
- API
- AI/ML
- Background Processing
- Containerization
- Cloud/Deployment
- Monitoring
- Version Control
- Testing


IMPORTANT
---------
Return ONLY JSON.

The JSON MUST contain:

project_name
technology_stack
architecture_alignment

technology_stack MUST be a list.

Each item MUST contain:

category
technology
purpose

Do not add extra fields.
"""

    # =========================================================
    # JSON OUTPUT
    # =========================================================

    return generate_structured(
        schema=TechStackResponse,
        system_prompt=SYSTEM_PROMPT,
        user_prompt=prompt,
        agent_name="Technology Stack Agent",
        max_tokens=2500
    )