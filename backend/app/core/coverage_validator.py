from app.schemas.requirement_coverage import CoverageReport
from app.agents.functional_generator import safe_name


def normalize(value):
    return safe_name(value) if value else ""


def validate_coverage(
    contract,
    database_design,
    application_spec=None
):
    report = CoverageReport(
        passed=True,
        unsupported_requirements=list(
            contract.unsupported_requirements
        )
    )

    entities = {
        normalize(entity.name): entity
        for entity in database_design.entities
    }

    # ENTITY AND FIELD COVERAGE

    for required_entity in contract.entities:

        entity_name = normalize(required_entity.name)

        actual_entity = entities.get(entity_name)

        if actual_entity is None:
            report.missing_entities.append(entity_name)
            continue

        actual_fields = {
            normalize(field.name): field
            for field in actual_entity.fields
        }

        for required_field in required_entity.fields:

            field_name = normalize(required_field.name)

            path = f"{entity_name}.{field_name}"

            actual_field = actual_fields.get(field_name)

            if actual_field is None:
                report.missing_fields.append(path)
                continue

            if actual_field.data_type != required_field.data_type:

                report.invalid_fields.append(
                    f"{path}: expected "
                    f"{required_field.data_type}, "
                    f"received {actual_field.data_type}"
                )

            if required_field.required and not actual_field.required:

                report.invalid_fields.append(
                    f"{path}: must be required"
                )

            if required_field.unique and not actual_field.unique:

                report.invalid_fields.append(
                    f"{path}: must be unique"
                )

            if required_field.numeric_constraint:

                if (
                    actual_field.numeric_constraint
                    != required_field.numeric_constraint
                ):
                    report.invalid_fields.append(
                        f"{path}: expected constraint "
                        f"{required_field.numeric_constraint}"
                    )

    # RELATIONSHIP COVERAGE

    relationships = {
        (
            normalize(rel.from_entity),
            normalize(rel.to_entity),
            normalize(rel.foreign_key)
        )
        for rel in database_design.relationships
    }

    for required_rel in contract.relationships:

        expected = (
            normalize(required_rel.from_entity),
            normalize(required_rel.to_entity),
            normalize(required_rel.foreign_key)
        )

        if expected not in relationships:

            report.missing_relationships.append(
                f"{expected[0]}.{expected[2]} "
                f"-> {expected[1]}"
            )

    # BUSINESS OPERATION COVERAGE

    if application_spec is not None:

        operations = {
            normalize(operation.name): operation
            for operation in application_spec.operations
        }

        for required_op in contract.operations:

            name = normalize(required_op.name)

            actual = operations.get(name)

            if actual is None:

                report.missing_operations.append(name)
                continue

            errors = []

            if normalize(actual.entity) != normalize(
                required_op.entity
            ):
                errors.append("incorrect entity")

            if actual.operation_type != required_op.operation_type:
                errors.append("incorrect operation type")

            if required_op.target_field:

                if normalize(actual.target_field) != normalize(
                    required_op.target_field
                ):
                    errors.append("incorrect target field")

            if required_op.target_value is not None:

                if (
                    type(actual.target_value)
                    is not type(required_op.target_value)
                    or actual.target_value
                    != required_op.target_value
                ):
                    errors.append("incorrect target value")

            if required_op.adjustment_direction:

                if (
                    actual.adjustment_direction
                    != required_op.adjustment_direction
                ):
                    errors.append("incorrect adjustment direction")

            expected_filters = {
                normalize(field)
                for field in required_op.filter_fields
            }

            actual_filters = {
                normalize(field)
                for field in actual.filter_fields
            }

            if expected_filters != actual_filters:
                errors.append("incorrect filter fields")

            if required_op.aggregation:

                if actual.aggregation != required_op.aggregation:
                    errors.append("incorrect aggregation")

            for error in errors:

                report.invalid_operations.append(
                    f"{name}: {error}"
                )

    # FINAL COVERAGE RESULT

    report.passed = not any([
        report.missing_entities,
        report.missing_fields,
        report.invalid_fields,
        report.missing_relationships,
        report.missing_operations,
        report.invalid_operations
    ])

    return report


def require_coverage(
    contract,
    database_design,
    application_spec=None
):
    report = validate_coverage(
        contract,
        database_design,
        application_spec
    )

    if not report.passed:

        errors = []

        for category in [
            "missing_entities",
            "missing_fields",
            "invalid_fields",
            "missing_relationships",
            "missing_operations",
            "invalid_operations"
        ]:

            for item in getattr(report, category):

                errors.append(f"{category}: {item}")

        raise ValueError(
            "Requirement coverage failed: "
            + "; ".join(errors)
        )

    return report
