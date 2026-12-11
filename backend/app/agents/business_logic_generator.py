import json


def generate_business_backend(spec):

    operations = {
        operation.name: operation.model_dump()
        for operation in spec.operations
    }

    return "\n\nOPERATIONS = " + repr(operations) + "\n" + '''
from sqlalchemy import func


@app.get("/api/operations")
def list_operations():
    return list(OPERATIONS.values())


def operation_value(entity, field, value):

    if field == "id":
        if isinstance(value, bool):
            raise HTTPException(422, "Invalid record ID")
        try:
            if not isinstance(value, (int, str)):
                raise ValueError()
            result = int(value)
            if result <= 0:
                raise ValueError()
            return result
        except (ValueError, TypeError):
            raise HTTPException(422, "Invalid record ID")

    return clean_data(entity, {field: value})[field]


def enforce_rules(connection, operation, values, record_id=None):

    entity = operation["entity"]
    table = get_table(entity)

    for rule in operation["rules"]:

        kind = rule["rule_type"]
        field = rule["field"]
        value = values.get(field)
        message = rule["message"]

        if kind == "required":
            valid = value is not None and value != ""

        elif kind == "positive":
            valid = (
                isinstance(value, (int, float))
                and not isinstance(value, bool)
                and value > 0
            )

        elif kind == "non_negative":
            valid = (
                isinstance(value, (int, float))
                and not isinstance(value, bool)
                and value >= 0
            )

        elif kind == "greater_than":
            other = values.get(rule["compare_field"])

            field_type = ENTITIES[entity]["fields"].get(field)

            try:
                if field_type == "datetime":
                    valid = (
                        datetime.fromisoformat(value)
                        > datetime.fromisoformat(other)
                    )
                elif field_type == "date":
                    valid = (
                        date.fromisoformat(value)
                        > date.fromisoformat(other)
                    )
                elif field_type == "time":
                    valid = (
                        time.fromisoformat(value)
                        > time.fromisoformat(other)
                    )
                else:
                    valid = (
                        value is not None
                        and other is not None
                        and value > other
                    )
            except (TypeError, ValueError):
                valid = False

        elif kind == "equals":
            if rule["compare_field"]:
                expected = values.get(rule["compare_field"])
            else:
                expected = operation_value(
                    entity, field, rule["value"]
                )

            valid = value == expected

        elif kind == "unique":

            query = select(table.c.id).where(
                table.c[field] == value
            )

            if record_id is not None:
                query = query.where(
                    table.c.id != record_id
                )

            valid = (
                connection.execute(query).first() is None
            )

        elif kind == "foreign_key_exists":

            target = ENTITIES[entity]["relationships"].get(field)

            if not target:
                raise HTTPException(
                    422, "Invalid foreign key rule"
                )

            target_table = get_table(target)

            valid = connection.execute(
                select(target_table.c.id).where(
                    target_table.c.id == value
                )
            ).first() is not None

        else:
            raise HTTPException(
                422, f"Unsupported business rule: {kind}"
            )

        if not valid:
            raise HTTPException(422, message)


@app.post("/api/operations/{operation_name}")
def execute_operation(operation_name: str, data: dict):

    operation = OPERATIONS.get(operation_name)

    if operation is None:
        raise HTTPException(404, "Operation not found")

    entity = operation["entity"]
    table = get_table(entity)
    kind = operation["operation_type"]

    inputs = {
        item["name"]: item
        for item in operation["inputs"]
    }

    allowed = set(inputs) | set(operation["filter_fields"])

    if kind in ("status_transition", "numeric_adjustment"):
        allowed.add("id")

    if kind == "numeric_adjustment":
        allowed.add("amount")

    unknown = set(data) - allowed

    if unknown:
        raise HTTPException(
            422, f"Unknown inputs: {sorted(unknown)}"
        )

    values = {}

    for field, value in data.items():

        if field == "amount" and kind == "numeric_adjustment":
            values[field] = value
        else:
            values[field] = operation_value(
                entity, field, value
            )

    for field, definition in inputs.items():

        if definition["required"] and values.get(field) is None:
            raise HTTPException(
                422, f"Required input: {field}"
            )

    try:
        with engine.begin() as connection:

            if kind in ("create", "conditional_create"):

                payload = clean_data(
                    entity, values, creating=True
                )

                enforce_rules(
                    connection, operation, payload
                )

                result = connection.execute(
                    table.insert().values(**payload)
                )

                output = {
                    "id": result.inserted_primary_key[0],
                    **payload
                }

            elif kind in (
                "status_transition", "numeric_adjustment"
            ):

                record_id = values.get("id")

                if record_id is None:
                    raise HTTPException(
                        422, "Record ID is required"
                    )

                current = connection.execute(
                    select(table).where(
                        table.c.id == record_id
                    )
                ).mappings().first()

                if current is None:
                    raise HTTPException(
                        404, "Record not found"
                    )

                field = operation["target_field"]

                if field == "id":
                    raise HTTPException(
                        422, "Cannot modify primary key"
                    )

                if kind == "status_transition":

                    new_value = operation_value(
                        entity,
                        field,
                        operation["target_value"]
                    )

                else:

                    amount = values.get("amount")

                    if amount is None:
                        amount = values.get(field)

                    amount = operation_value(
                        entity, field, amount
                    )

                    if amount is None or current[field] is None:
                        raise HTTPException(
                            422, "Adjustment amount required"
                        )

                    if amount <= 0:
                        raise HTTPException(
                            422, "Amount must be positive"
                        )

                    direction = operation.get(
                        "adjustment_direction", "increase"
                    )

                    if direction == "decrease":
                        adjusted_value = current[field] - amount
                    else:
                        adjusted_value = current[field] + amount

                    new_value = operation_value(
                        entity,
                        field,
                        adjusted_value
                    )

                updated = {
                    **dict(current),
                    field: new_value
                }

                enforce_rules(
                    connection,
                    operation,
                    updated,
                    record_id
                )

                result = connection.execute(
                    table.update()
                    .where(table.c.id == record_id)
                    .where(table.c[field] == current[field])
                    .values({field: new_value})
                )

                if result.rowcount != 1:
                    raise HTTPException(
                        409, "Record changed; retry operation"
                    )

                output = updated

            elif kind in ("filtered_list", "aggregate"):

                enforce_rules(
                    connection, operation, values
                )

                filters = []

                for field in operation["filter_fields"]:

                    if values.get(field) is not None:
                        filters.append(
                            table.c[field] == values[field]
                        )

                if kind == "filtered_list":

                    query = select(table).where(*filters)

                    rows = connection.execute(
                        query.limit(500)
                    ).mappings().all()

                    output = {
                        "records": [dict(row) for row in rows],
                        "count": len(rows)
                    }

                else:

                    aggregation = operation["aggregation"]
                    field = operation["target_field"]

                    if aggregation == "count":
                        expression = func.count(table.c.id)
                    else:
                        functions = {
                            "sum": func.sum,
                            "average": func.avg,
                            "min": func.min,
                            "max": func.max
                        }

                        expression = functions[aggregation](
                            table.c[field]
                        )

                    query = select(expression).where(*filters)

                    output = {
                        "aggregation": aggregation,
                        "value": connection.execute(query).scalar()
                    }

            else:
                raise HTTPException(
                    422, "Unsupported operation type"
                )

        return {
            "status": "success",
            "operation": operation_name,
            "message": operation["success_message"],
            "result": output
        }

    except IntegrityError:
        raise HTTPException(
            409, "Database constraint violation"
        )
'''


def extend_project_with_operations(project_data, spec):

    files = {
        item["path"]: item["content"]
        for item in project_data["files"]
    }

    backend_path = "backend/app/main.py"

    if backend_path not in files:
        raise ValueError("Generated backend not found")

    files[backend_path] += generate_business_backend(spec)

    files["database/application_spec.json"] = (
        spec.model_dump_json(indent=2)
    )

    compile(
        files[backend_path],
        backend_path,
        "exec"
    )


    from app.agents.operation_frontend_generator import (
        generate_operation_frontend,
        generate_operation_css
    )

    frontend_path = "frontend/src/App.jsx"

    frontend = files[frontend_path]

    anchor = '<main className="container">'

    if anchor not in frontend:
        raise ValueError("Frontend integration point not found")

    frontend = (
        'import BusinessOperations from "./BusinessOperations";\n'
        + frontend
    )

    component = (
        '\n<BusinessOperations '
        'refreshKey={relationshipVersion} '
        'onComplete={() => { '
        'setRelationshipVersion(n => n + 1); '
        'loadRecords(active); '
        '}} />\n'
    )

    frontend = frontend.replace(
        anchor,
        anchor + component,
        1
    )

    files[frontend_path] = frontend

    files["frontend/src/BusinessOperations.jsx"] = (
        generate_operation_frontend()
    )

    files["frontend/src/index.css"] = (
        files.get("frontend/src/index.css", "")
        + generate_operation_css()
    )

    project_data["files"] = [

        {"path": path, "content": content}
        for path, content in files.items()
    ]

    return project_data
