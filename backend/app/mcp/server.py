import ast
import hashlib
import json
import re
import zipfile

from pathlib import Path, PurePosixPath
from mcp.server.fastmcp import FastMCP


mcp = FastMCP("SDLC Project Validation Server")

BASE_DIR = Path(__file__).resolve().parents[2]

PROJECTS_DIR = (
    BASE_DIR / "generated_projects"
).resolve()


def resolve_project(project_name: str) -> Path:

    if not re.fullmatch(
        r"[A-Za-z0-9_-]+", project_name
    ):
        raise ValueError("Invalid project name")

    path = (PROJECTS_DIR / project_name).resolve()

    if path.parent != PROJECTS_DIR:
        raise ValueError("Invalid project path")

    if not path.is_dir():
        raise ValueError("Project not found")

    return path


def safe_file(root: Path, relative: str) -> Path:

    path = (root / relative).resolve()

    if not path.is_relative_to(root):
        raise ValueError("Unsafe file path")

    return path


def load_json(root: Path, relative: str):

    return json.loads(
        safe_file(root, relative).read_text(
            encoding="utf-8"
        )
    )


def _validate_python_code(root: Path) -> dict:
    """Validate generated Python syntax without executing code."""


    errors = []
    checked = 0

    for path in sorted(root.rglob("*.py")):

        relative = path.relative_to(root)

        if any(
            part in {
                "venv", ".venv",
                "node_modules", "__pycache__"
            }
            for part in relative.parts
        ):
            continue

        try:

            source = safe_file(
                root, str(relative)
            ).read_text(encoding="utf-8")

            ast.parse(
                source,
                filename=str(relative)
            )

            checked += 1

        except Exception as exc:

            errors.append({
                "file": str(relative),
                "error": str(exc)
            })

    return {
        "tool": "validate_python_code",
        "passed": checked > 0 and not errors,
        "files_checked": checked,
        "errors": errors
    }


def _validate_database_schema(root: Path) -> dict:
    """Validate generated entity metadata and foreign keys."""


    entities = load_json(
        root, "database/entities.json"
    )

    errors = []
    field_count = 0
    relationship_count = 0

    supported_types = {
        "string", "text", "integer",
        "float", "boolean", "date",
        "time", "datetime"
    }

    if not entities:
        errors.append("No database entities")

    for name, entity in entities.items():

        fields = entity.get("fields", {})
        rules = entity.get("rules", {})

        field_count += len(fields)

        for field, data_type in fields.items():

            if data_type not in supported_types:

                errors.append(
                    f"{name}.{field}: unsupported type"
                )

            constraint = rules.get(
                field, {}
            ).get("numeric_constraint")

            if constraint not in (
                None, "positive", "non_negative"
            ):

                errors.append(
                    f"{name}.{field}: invalid constraint"
                )

            if constraint and data_type not in {
                "integer", "float"
            }:

                errors.append(
                    f"{name}.{field}: invalid numeric type"
                )

        for field, target in entity.get(
            "relationships", {}
        ).items():

            relationship_count += 1

            if target not in entities:

                errors.append(
                    f"{name}.{field}: missing target {target}"
                )

            if fields.get(field) != "integer":

                errors.append(
                    f"{name}.{field}: invalid foreign key"
                )

    return {
        "tool": "validate_database_schema",
        "passed": not errors,
        "entities": len(entities),
        "fields": field_count,
        "relationships": relationship_count,
        "errors": errors
    }


def _inspect_project_files(root: Path) -> dict:
    """Check that essential generated project files exist."""


    required = [
        "README.md",
        "backend/requirements.txt",
        "backend/app/main.py",
        "backend/tests/test_api.py",
        "frontend/package.json",
        "frontend/index.html",
        "frontend/src/App.jsx",
        "frontend/src/BusinessOperations.jsx",
        "frontend/src/RelationshipSelect.jsx",
        "frontend/src/OperationResult.jsx",
        "database/entities.json",
        "database/application_spec.json"
    ]

    missing = []

    for relative in required:

        path = safe_file(root, relative)

        if not path.is_file() or path.stat().st_size == 0:

            missing.append(relative)

    return {
        "tool": "inspect_project_files",
        "passed": not missing,
        "required_files": len(required),
        "verified_files": len(required) - len(missing),
        "missing_files": missing
    }


def _validate_business_operations(
    root: Path
) -> dict:
    """Validate generated business operation definitions."""


    entities = load_json(
        root, "database/entities.json"
    )

    specification = load_json(
        root, "database/application_spec.json"
    )

    operations = specification.get("operations", [])

    supported = {
        "create",
        "conditional_create",
        "status_transition",
        "numeric_adjustment",
        "filtered_list",
        "aggregate"
    }

    errors = []
    names = set()

    if not operations:
        errors.append("No business operations")

    for operation in operations:

        name = operation.get("name")
        entity = operation.get("entity")
        kind = operation.get("operation_type")

        if not name or name in names:

            errors.append(
                f"Invalid or duplicate operation: {name}"
            )

        names.add(name)

        if entity not in entities:

            errors.append(
                f"{name}: unknown entity"
            )

            continue

        if kind not in supported:

            errors.append(
                f"{name}: unsupported operation type"
            )

        fields = entities[entity].get("fields", {})

        target = operation.get("target_field")

        if target and target not in fields and target != "id":

            errors.append(
                f"{name}: invalid target field"
            )

        for field in operation.get("filter_fields", []):

            if field not in fields and field != "id":

                errors.append(
                    f"{name}: invalid filter field {field}"
                )

        if kind == "numeric_adjustment":

            if fields.get(target) not in {
                "integer", "float"
            }:

                errors.append(
                    f"{name}: invalid numeric target"
                )

            if operation.get(
                "adjustment_direction"
            ) not in {"increase", "decrease"}:

                errors.append(
                    f"{name}: invalid adjustment direction"
                )

        if kind == "status_transition":

            if not target or target == "id":

                errors.append(
                    f"{name}: invalid status target"
                )

            if operation.get("target_value") is None:

                errors.append(
                    f"{name}: missing status value"
                )

        if kind == "aggregate":

            if operation.get("aggregation") not in {
                "count", "sum", "average", "min", "max"
            }:

                errors.append(
                    f"{name}: invalid aggregation"
                )

    return {
        "tool": "validate_business_operations",
        "passed": not errors,
        "operations": len(operations),
        "operation_names": sorted(
            name for name in names if name
        ),
        "errors": errors
    }


@mcp.tool()
def verify_project_zip(project_name: str) -> dict:
    """Verify ZIP integrity and exact source consistency."""

    from app.mcp.archive_validator import (
        verify_archive_consistency
    )

    root = resolve_project(project_name)

    archive = root.parent / f"{project_name}.zip"

    return verify_archive_consistency(
        root,
        archive,
        project_name
    )



def _validate_backend_runtime(root: Path) -> dict:
    """Execute generated backend smoke tests in a temporary workspace."""

    from app.mcp.runtime_validator import validate_backend


    return validate_backend(root)


def _validate_frontend_build(root: Path) -> dict:
    """Install frontend dependencies and verify production compilation."""

    from app.mcp.runtime_validator import validate_frontend


    return validate_frontend(root)



def validate_archived_source(
    project_name,
    expected_hash,
    validator,
    tool_name
):

    import tempfile

    from app.mcp.archive_validator import (
        extract_verified_archive,
        ARCHIVE_POLICY_VERSION
    )

    try:

        root = resolve_project(project_name)

        archive = root.parent / f"{project_name}.zip"

        with tempfile.TemporaryDirectory(
            prefix="sdlc_verified_archive_"
        ) as workspace:

            extracted = Path(workspace).resolve() / project_name

            fingerprint = extract_verified_archive(
                archive,
                project_name,
                extracted,
                expected_hash
            )

            report = validator(extracted)

            if report.get("tool") != tool_name:
                raise ValueError(
                    "Incorrect validation tool identity"
                )

            report.update({
                "archive_sha256": fingerprint,
                "archive_policy": ARCHIVE_POLICY_VERSION,
                "validation_source": "verified_archive"
            })

            return report

    except Exception as exc:

        return {
            "tool": tool_name,
            "passed": False,
            "errors": [str(exc)]
        }



@mcp.tool()
def validate_python_code(
    project_name: str,
    expected_hash: str
) -> dict:
    """Validate source extracted from the verified ZIP archive."""

    return validate_archived_source(
        project_name,
        expected_hash,
        _validate_python_code,
        "validate_python_code"
    )



@mcp.tool()
def validate_database_schema(
    project_name: str,
    expected_hash: str
) -> dict:
    """Validate source extracted from the verified ZIP archive."""

    return validate_archived_source(
        project_name,
        expected_hash,
        _validate_database_schema,
        "validate_database_schema"
    )



@mcp.tool()
def inspect_project_files(
    project_name: str,
    expected_hash: str
) -> dict:
    """Validate source extracted from the verified ZIP archive."""

    return validate_archived_source(
        project_name,
        expected_hash,
        _inspect_project_files,
        "inspect_project_files"
    )



@mcp.tool()
def validate_business_operations(
    project_name: str,
    expected_hash: str
) -> dict:
    """Validate source extracted from the verified ZIP archive."""

    return validate_archived_source(
        project_name,
        expected_hash,
        _validate_business_operations,
        "validate_business_operations"
    )



@mcp.tool()
def validate_backend_runtime(
    project_name: str,
    expected_hash: str
) -> dict:
    """Validate source extracted from the verified ZIP archive."""

    return validate_archived_source(
        project_name,
        expected_hash,
        _validate_backend_runtime,
        "validate_backend_runtime"
    )



@mcp.tool()
def validate_frontend_build(
    project_name: str,
    expected_hash: str
) -> dict:
    """Validate source extracted from the verified ZIP archive."""

    return validate_archived_source(
        project_name,
        expected_hash,
        _validate_frontend_build,
        "validate_frontend_build"
    )


if __name__ == "__main__":
    mcp.run(transport="stdio")
