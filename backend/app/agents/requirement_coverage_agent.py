from app.core.structured_output import generate_structured

from app.schemas.requirement_coverage import (
    RequirementCoverageContract
)


SYSTEM_PROMPT = """
You are a software requirement coverage analyst.

Extract a compact implementation contract from the
original user request.

RULES:

- Preserve every explicitly requested entity.
- Preserve every explicitly requested field.
- Use consistent snake_case names.
- Use singular entity names.
- Preserve required field data types.
- Include necessary foreign key fields.
- Relationships point from child to parent.
- Preserve explicitly requested numerical constraints.
- Non-negative permits zero.
- Positive excludes zero.
- Do not invent unnecessary requirements.

SUPPORTED BUSINESS OPERATIONS:

1. create
2. conditional_create
3. status_transition
4. numeric_adjustment
5. filtered_list
6. aggregate

For numeric adjustments:
- Specify the numeric target field.
- Specify increase or decrease.
- Preserve resulting-value constraints in entity fields
  when they are global invariants.

For status transitions:
- Specify target_field and target_value.
- Preserve Boolean values as true or false.

For filtered lists:
- Specify all requested filter_fields.

For aggregates:
- Specify the aggregation function.
- Specify target_field when required.

Use consistent operation names.

Report unsupported requirements explicitly.

Unsupported capabilities include:
- Authentication and authorization
- Payment processing
- External API integrations
- Actual email or SMS delivery
- AI model training and prediction
- Scheduling overlap detection
- Complex multi-entity transactional workflows

Do not represent unsupported functionality as
a supported operation.

Keep the output compact.
Return valid JSON only.
"""


SYSTEM_PROMPT += """

MANDATORY JSON FORMATTING RULES:

1. Every entity must be a complete JSON object.
2. Never insert empty strings or null entries into entities.
3. Every list field must contain a JSON array.
4. Use [] for empty lists, never null.
5. For operations without filters, use "filter_fields": [].
6. For filtered_list operations, preserve all required filter fields.
7. Preserve every explicitly requested entity and operation.
8. Do not insert placeholder objects or placeholder strings.
9. Return only valid JSON matching the provided schema.

"""


def generate_requirement_coverage(
    project_idea: str
) -> RequirementCoverageContract:

    return generate_structured(
        schema=RequirementCoverageContract,
        system_prompt=SYSTEM_PROMPT,
        user_prompt=project_idea,
        agent_name="Requirement Coverage Agent",
        max_tokens=2500
    )
