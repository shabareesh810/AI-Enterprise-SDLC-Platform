from app.core.coverage_validator import require_coverage
from app.schemas.requirement_coverage import RequirementCoverageContract
import json
import time

from app.core.llm import llm
from app.schemas.requirement import RequirementResponse
from app.schemas.architecture import ArchitectureResponse
from app.schemas.tech_stack import TechStackResponse
from app.schemas.database import DatabaseDesignResponse


SYSTEM_PROMPT = """
You are an expert database architect.

Generate a practical database design for a
functional application prototype.

Return ONLY a valid JSON object.

RULES:

- Include every explicitly requested entity.
- Add supporting entities only when necessary.
- Keep the database design compact.
- Never silently omit mandatory entities.
- Include approximately 5 to 10 fields per entity.
- Prioritize actual functional requirements.
- Include an integer primary key named id.
- Include meaningful business fields.
- For integer and float fields, specify numeric_constraint
  when required by the business requirements.
- Use non_negative when zero is allowed.
- Use positive when the value must be strictly above zero.
- Otherwise omit numeric_constraint or use null.
- Never apply numeric constraints to non-numeric fields.
- Preserve the user's exact numerical validation requirements.
- Include explicit foreign key fields.
- Relationships must point from child to parent.
- Use only these field types:
  string, text, integer, float, boolean,
  date, time, datetime.
- Never use jsonb, varchar, uuid or SQL types.
- Use short descriptions or omit descriptions.
- Do not include password or token fields.
- Do not generate SQL.
- Do not generate markdown.
- Avoid unnecessary metadata.
- Ensure every JSON object and array is closed.
"""


def generate_database_design(
    requirements: RequirementResponse,
    architecture: ArchitectureResponse,
    tech_stack: TechStackResponse,
    project_idea: str = "",
    coverage_contract: RequirementCoverageContract | None = None,
) -> DatabaseDesignResponse:

    example = {
        "project_name": "Example",
        "database_type": "SQLite",
        "schema_name": "main",
        "entities": [
            {
                "name": "Product",
                "purpose": "Manage products",
                "fields": [
                    {
                        "name": "id",
                        "data_type": "integer",
                        "required": True,
                        "unique": True
                    },
                    {
                        "name": "name",
                        "data_type": "string",
                        "required": True
                    },
                    {
                        "name": "price",
                        "data_type": "float",
                        "required": True
                    }
                ]
            }
        ],
        "relationships": [],
        "indexes": [],
        "constraints": [],
        "design_notes": []
    }

    prompt = f"""
Generate a database design for this project.

ORIGINAL USER REQUEST:
{project_idea}

Preserve every explicitly requested entity,
field, data type and relationship.
Prioritize original user requirements over
optional architectural suggestions.

PROJECT:
{requirements.project_name}

OVERVIEW:
{requirements.overview}

FUNCTIONAL REQUIREMENTS:
{json.dumps(requirements.functional_requirements, default=str)}

MODULES:
{json.dumps(requirements.modules, default=str)}

SUGGESTED ENTITIES:
{json.dumps([
    entity.model_dump()
    for entity in architecture.database_entities
])}

Generate the fields necessary to support
the requested application operations.

The prototype uses SQLite.

Follow this compact JSON format:

{json.dumps(example)}

For relationships, use:

{{
    "from_entity": "Order",
    "to_entity": "Customer",
    "relationship": "many-to-one",
    "foreign_key": "customer_id"
}}

For indexes, use:

{{
    "entity": "Product",
    "fields": ["name"]
}}

For constraints, use:

{{
    "entity": "Product",
    "constraint_type": "UNIQUE",
    "details": "name"
}}

Omit optional field descriptions and default
values unless they are essential.

Do not generate key_fields.
The application derives them automatically.

Return only valid JSON.
"""

    if coverage_contract is not None:

        prompt += (
            "\nMANDATORY REQUIREMENT CONTRACT:\n"
            + coverage_contract.model_dump_json(
                exclude_none=True,
                exclude_defaults=True
            )
            + "\nPreserve exact entity and field names."
            + "\nImplement every required relationship and constraint."
            + "\nThe contract is a requirements reference, not the output schema."
            + "\nReturn the complete database response structure described above."
            + "\nInclude purpose for every entity."
            + "\nInclude relationship type for every foreign key relationship."
            + "\nInclude an integer id field in every entity."
            + "\nOmitted required flags in the contract default to true."
            + "\nOmitted unique flags default to false."
        )

    structured_llm = llm.bind(
        max_completion_tokens=4000,
        temperature=0.1,
        response_format={"type": "json_object"}
    )

    last_error = None
    retry_feedback = ""

    for attempt in range(1, 4):

        try:
            response = structured_llm.invoke([
                ("system", SYSTEM_PROMPT),
                ("human", prompt + retry_feedback)
            ])

            data = json.loads(response.content)

            # Complete descriptive metadata only.
            for entity in data.get("entities", []):

                if isinstance(entity, dict):

                    if not entity.get("purpose"):

                        name = entity.get("name", "")

                        if name:
                            entity["purpose"] = (
                                f"Store and manage {name} records"
                            )

            for relationship in data.get("relationships", []):

                if isinstance(relationship, dict):

                    if (
                        not relationship.get("relationship")
                        and relationship.get("from_entity")
                        and relationship.get("to_entity")
                        and relationship.get("foreign_key")
                    ):
                        relationship["relationship"] = (
                            "many-to-one"
                        )

            for entity in data.get("entities", []):

                entity["key_fields"] = [
                    field["name"]
                    for field in entity.get("fields", [])
                ]

            design = DatabaseDesignResponse.model_validate(
                data
            )

            if not design.entities:
                raise ValueError("No entities generated")

            entity_map = {
                entity.name.lower(): entity
                for entity in design.entities
            }

            if len(entity_map) != len(design.entities):
                raise ValueError("Duplicate entities")

            for entity in design.entities:

                if not entity.fields:
                    raise ValueError(
                        f"No fields for {entity.name}"
                    )

                names = [
                    field.name.lower()
                    for field in entity.fields
                ]

                if len(names) != len(set(names)):
                    raise ValueError(
                        f"Duplicate fields in {entity.name}"
                    )

                if "id" not in names:
                    raise ValueError(
                        f"Missing id in {entity.name}"
                    )

                primary_key = next(
                    field for field in entity.fields
                    if field.name.lower() == "id"
                )

                if primary_key.data_type != "integer":
                    raise ValueError(
                        f"Invalid primary key in {entity.name}"
                    )

            for relationship in design.relationships:

                source = entity_map.get(
                    relationship.from_entity.lower()
                )

                target = entity_map.get(
                    relationship.to_entity.lower()
                )

                if source is None or target is None:
                    raise ValueError(
                        "Invalid relationship entity"
                    )

                foreign_key = relationship.foreign_key

                if not foreign_key:
                    raise ValueError(
                        "Missing relationship foreign key"
                    )

                if not any(
                    field.name.lower() == foreign_key.lower()
                    and field.data_type == "integer"
                    for field in source.fields
                ):
                    raise ValueError(
                        f"Invalid foreign key: "
                        f"{source.name}.{foreign_key}"
                    )

            print(
                f"Database Agent succeeded on attempt {attempt}",
                flush=True
            )

            print("Entities:", len(design.entities))

            print(
                "Fields:",
                sum(
                    len(entity.fields)
                    for entity in design.entities
                )
            )

            if coverage_contract is not None:

                require_coverage(
                    coverage_contract,
                    design
                )

                print("DATABASE COVERAGE PASSED")

            return design

        except Exception as error:

            last_error = error

            print(
                f"Attempt {attempt}/3 failed: "
                f"{type(error).__name__}",
                flush=True
            )

            if hasattr(error, "errors"):

                details = [
                    {
                        "location": item["loc"],
                        "message": item["msg"]
                    }
                    for item in error.errors()[:5]
                ]

                feedback = json.dumps(details, default=str)

            elif isinstance(error, ValueError):
                feedback = str(error)[:500]

            else:
                feedback = type(error).__name__

            print("Validation feedback:", feedback)

            retry_feedback = (
                "\nPrevious response failed: "
                + feedback
                + "\nGenerate compact, valid JSON. "
                "Preserve all mandatory contract entities and fields."
            )

            if attempt < 3:
                status = getattr(
                    error, "status_code", None
                )

                if status == 413:
                    raise RuntimeError(
                        "Agent request exceeds token budget"
                    ) from error

                time.sleep(60 if status == 429 else 2)

    raise RuntimeError(
        "Database Agent failed after three attempts"
    ) from last_error
