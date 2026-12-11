from app.core.coverage_validator import require_coverage
from app.schemas.requirement_coverage import RequirementCoverageContract
import json
import time
import re

from app.core.llm import llm

from app.schemas.requirement import RequirementResponse
from app.schemas.database import DatabaseDesignResponse
from app.schemas.application_spec import ApplicationSpecResponse


SYSTEM_PROMPT = """
You are an expert software application designer.

Convert functional requirements into executable
business operation specifications.

Return ONLY valid JSON.

Rules:
- Prioritize every explicitly requested supported operation.
- Do not stop after generating only three operations.
- Report omitted or unsupported operations in limitations.
- Preserve the exact requested validation semantics.
- Non-negative means zero is allowed.
- Positive means strictly greater than zero.
- Use only existing database entities and fields.
- Do not invent missing database fields.
- Prioritize application-specific functionality.
- Avoid generic CRUD operations where possible.
- Use snake_case operation names.
- Never generate executable source code.
- Do not claim external integrations are implemented.
- Do not generate authentication or payment processing.
- Report unsupported requirements in limitations.
- Keep descriptions short.
- Operation labels must accurately describe implemented behavior.
- Creating a notification record is not sending a notification.
- Registering an integration is not connecting to an external system.
- Filtered retrieval is not free-slot calculation.
- For scheduling operations, include greater_than rules
  comparing end time against start time.
- Report scheduling conflict prevention as a limitation
  unless a supported overlap rule can express it.
- For filtered_list and aggregate operations, include
  inputs corresponding to the filter_fields.
- Always report unsupported functional requirements
  in the limitations list.
- Never claim that unsupported AI features, authentication,
  external services or compliance are implemented.
- Use only operation types and rule types defined
  in the supplied JSON schema.
"""


def normalize(value):
    value = re.sub(
        r"([a-z0-9])([A-Z])",
        r"\1_\2",
        value
    )

    return re.sub(
        r"[^a-z0-9_]+",
        "_",
        value.lower()
    ).strip("_")


def validate_spec(spec, database_design):

    entities = {
        normalize(entity.name): {
            normalize(field.name): field.data_type
            for field in entity.fields
        }
        for entity in database_design.entities
    }

    operation_names = set()

    for operation in spec.operations:

        operation.name = normalize(operation.name)
        operation.entity = normalize(operation.entity)

        if not operation.name:
            raise ValueError("Empty operation name")

        if operation.name in operation_names:
            raise ValueError(
                f"Duplicate operation: {operation.name}"
            )

        operation_names.add(operation.name)

        if operation.entity not in entities:
            raise ValueError(
                f"Unknown entity: {operation.entity}"
            )

        fields = entities[operation.entity]
        input_names = set()

        for item in operation.inputs:

            item.name = normalize(item.name)

            if item.name in input_names:
                raise ValueError(
                    f"Duplicate input: {item.name}"
                )

            input_names.add(item.name)

            if (
                operation.operation_type == "numeric_adjustment"
                and item.name == "amount"
            ):
                target = normalize(
                    operation.target_field or ""
                )

                if fields.get(target) not in (
                    "integer", "float"
                ):
                    raise ValueError(
                        "Adjustment requires numeric target"
                    )

                if item.data_type != fields[target]:
                    raise ValueError(
                        "Amount type must match target field"
                    )

                item.required = True
                continue

            if item.name not in fields:
                raise ValueError(
                    f"Unknown input: {item.name}"
                )

            if item.data_type != fields[item.name]:
                raise ValueError(
                    f"Incorrect input type: {item.name}"
                )

        if operation.target_field:

            operation.target_field = normalize(
                operation.target_field
            )

            if operation.target_field not in fields:
                raise ValueError(
                    f"Invalid target: {operation.target_field}"
                )

        operation.filter_fields = [
            normalize(field)
            for field in operation.filter_fields
        ]

        for field in operation.filter_fields:

            if field not in fields:
                raise ValueError(
                    f"Invalid filter: {field}"
                )

        # Adjustment amounts are validated directly
        # by the business operation execution engine.
        # They are inputs, not database columns.

        if operation.operation_type == "numeric_adjustment":

            operation.rules = [
                rule
                for rule in operation.rules
                if not (
                    normalize(rule.field) == "amount"
                    and rule.rule_type in (
                        "positive",
                        "non_negative",
                        "required"
                    )
                )
            ]

        for rule in operation.rules:

            rule.field = normalize(rule.field)

            if rule.field not in fields:
                raise ValueError(
                    f"Invalid rule field: {rule.field}"
                )

            if rule.compare_field:

                rule.compare_field = normalize(
                    rule.compare_field
                )

                if rule.compare_field not in fields:
                    raise ValueError(
                        f"Invalid comparison: "
                        f"{rule.compare_field}"
                    )

        if operation.operation_type in (
            "status_transition",
            "numeric_adjustment"
        ):

            if not operation.target_field:
                raise ValueError(
                    "Missing target field"
                )

            if operation.target_field == "id":
                raise ValueError(
                    "Primary key cannot be modified"
                )

        if operation.operation_type == "status_transition":

            if operation.target_value is None:
                raise ValueError(
                    "Missing transition value"
                )

        if operation.operation_type == "numeric_adjustment":

            if fields[operation.target_field] not in (
                "integer", "float"
            ):
                raise ValueError(
                    "Adjustment requires numeric field"
                )

        if operation.operation_type == "numeric_adjustment":

            if input_names != {"id", "amount"}:
                raise ValueError(
                    "Numeric adjustments require exactly "
                    "id and amount inputs"
                )

            if operation.filter_fields:
                raise ValueError(
                    "Numeric adjustments cannot use filters"
                )

        if operation.operation_type == "status_transition":

            if input_names != {"id"}:
                raise ValueError(
                    "Status transitions require only id"
                )

            target_type = fields[operation.target_field]
            value = operation.target_value

            if target_type == "boolean":
                if not isinstance(value, bool):
                    raise ValueError(
                        "Boolean target requires true or false"
                    )

            elif target_type == "integer":
                if type(value) is not int:
                    raise ValueError(
                        "Integer target requires integer value"
                    )

            elif target_type == "float":
                if type(value) not in (int, float):
                    raise ValueError(
                        "Float target requires numeric value"
                    )

            elif not isinstance(value, str):
                raise ValueError(
                    "Text or date target requires string value"
                )

        if operation.operation_type in (
            "create", "conditional_create"
        ):
            entity_definition = next(
                entity
                for entity in database_design.entities
                if normalize(entity.name) == operation.entity
            )

            required_fields = {
                normalize(field.name)
                for field in entity_definition.fields
                if field.required
                and normalize(field.name) != "id"
            }

            if "id" in input_names:
                raise ValueError(
                    "Creation must not accept generated id"
                )

            if not required_fields.issubset(input_names):
                raise ValueError(
                    f"Missing required fields: "
                    f"{sorted(required_fields - input_names)}"
                )

            for item in operation.inputs:
                if item.name in required_fields:
                    item.required = True

        if operation.operation_type == "aggregate":

            if not operation.aggregation:
                raise ValueError(
                    "Missing aggregation function"
                )

            if operation.aggregation != "count":

                if fields.get(operation.target_field) not in (
                    "integer", "float"
                ):
                    raise ValueError(
                        "Aggregation requires numeric field"
                    )

    return spec


def generate_application_spec(
    requirements: RequirementResponse,
    database_design: DatabaseDesignResponse,
    project_idea: str = "",
    coverage_contract: RequirementCoverageContract | None = None
) -> ApplicationSpecResponse:

    database = [
        {
            "entity": normalize(entity.name),
            "fields": [
                {
                    "name": normalize(field.name),
                    "type": field.data_type,
                    "required": field.required
                }
                for field in entity.fields
            ]
        }
        for entity in database_design.entities
    ]

    prompt = f"""
ORIGINAL USER REQUEST:
{project_idea}

Cover explicitly requested supported operations.
Report missing database dependencies.
Never silently omit requested functionality.

PROJECT:
{requirements.project_name}

OVERVIEW:
{requirements.overview}

FUNCTIONAL REQUIREMENTS:
{json.dumps(requirements.functional_requirements)}

DATABASE:
{json.dumps(database)}

RELATIONSHIPS:
{json.dumps([
    relationship.model_dump()
    for relationship in database_design.relationships
])}

JSON SCHEMA:
{json.dumps(
    ApplicationSpecResponse.model_json_schema()
)}

Generate useful business operations using only
the supplied database entities and fields.

For creation operations include all required
database fields except the generated id.

For status transitions specify target_field
and target_value.

For numeric adjustments:
- Set target_field to an existing numeric database field.
- Set adjustment_direction to increase or decrease.
- Inputs must be exactly id and amount.
- id must be integer.
- amount must match the target field data type.
- amount is always a positive magnitude.
- amount is an operation input, NOT a database field.
- Never generate business rules targeting amount.
- The execution engine automatically validates
  that amount is present and strictly positive.
- Business rules must target existing database fields.
- For stock decrease, add a non_negative rule
  targeting the resulting stock quantity field.
- Never invent change_quantity or other input aliases.
- Add a non_negative rule on stock or balance fields
  when negative resulting values are prohibited.

For status transitions:
- Inputs must contain only id.
- Use true or false for Boolean target fields.
- Use numeric values for numeric target fields.
- Use strings for text target fields.

Never generate no_overlap rules.
Report overlap prevention as unsupported.

Keep the JSON compact and descriptions brief.

For filtered lists specify filter_fields.

For aggregation specify aggregation and
target_field when necessary.

Return valid JSON only.
"""

    if coverage_contract is not None:

        prompt += (
            "\nMANDATORY REQUIREMENT CONTRACT:\n"
            + coverage_contract.model_dump_json(
                exclude_none=True,
                exclude_defaults=True
            )
            + "\nPreserve exact operation names and semantics."
            + "\nImplement every supported mandatory operation."
            + "\nDo not add conflicting validation rules."
        )

    structured_llm = llm.bind(
        temperature=0.1,
        max_completion_tokens=3500,
        response_format={"type": "json_object"}
    )

    last_error = None
    feedback = ""

    for attempt in range(1, 4):

        try:

            response = structured_llm.invoke([
                ("system", SYSTEM_PROMPT),
                ("human", prompt + feedback)
            ])

            data = json.loads(response.content)

            spec = ApplicationSpecResponse.model_validate(
                data
            )

            spec = validate_spec(
                spec,
                database_design
            )

            print(
                f"Application Specification Agent "
                f"succeeded on attempt {attempt}",
                flush=True
            )

            print(
                "Business operations:",
                len(spec.operations)
            )

            if coverage_contract is not None:

                require_coverage(
                    coverage_contract,
                    database_design,
                    spec
                )

                spec.limitations = list(dict.fromkeys(
                    spec.limitations
                    + coverage_contract.unsupported_requirements
                ))

                print("APPLICATION COVERAGE PASSED")

            return spec

        except Exception as error:

            last_error = error

            print(
                f"Attempt {attempt}/3 failed:",
                type(error).__name__,
                flush=True
            )

            details = str(error)[:300]

            print("Validation feedback:", details)

            feedback = (
                "\nPrevious response failed: "
                + details
                + "\nCorrect the specification."
            )

            status = getattr(error, "status_code", None)

            if status == 413:
                raise RuntimeError(
                    "Application specification request exceeds "
                    "the model token budget"
                ) from error

            if attempt < 3:
                time.sleep(60 if status == 429 else 2)

    raise RuntimeError(
        "Application Specification Agent failed"
    ) from last_error
