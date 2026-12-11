import hashlib
import json
import os
import re

from pathlib import Path
from uuid import uuid4
from datetime import datetime, timezone


BASE_DIR = Path(__file__).resolve().parents[2]

PROJECTS_DIR = (
    BASE_DIR / "generated_projects"
).resolve()

APPROVAL_DIR = BASE_DIR / "debug_cache" / "mcp_approvals"

from app.mcp.validation_policy import (
    EXPECTED_TOOLS,
    validation_passed
)


def project_paths(project_name):

    if not re.fullmatch(
        r"[A-Za-z0-9_-]+", project_name
    ):
        raise ValueError("Invalid project name")

    archive = (
        PROJECTS_DIR / f"{project_name}.zip"
    ).resolve()

    if archive.parent != PROJECTS_DIR.resolve():
        raise ValueError("Invalid archive path")

    approval = APPROVAL_DIR / f"{project_name}.json"

    return archive, approval


def calculate_sha256(path):

    digest = hashlib.sha256()

    with path.open("rb") as file:

        for chunk in iter(
            lambda: file.read(1024 * 1024), b""
        ):
            digest.update(chunk)

    return digest.hexdigest()


def save_approval(project_name, report):

    reports = report.get("reports", [])

    if (
        report.get("project_name") != project_name
        or not validation_passed(report)
    ):
        raise ValueError(
            "Cannot approve unvalidated project"
        )

    archive, approval = project_paths(project_name)

    if not archive.is_file():
        raise FileNotFoundError("ZIP not found")

    zip_report = next(
        item for item in reports
        if item.get("tool") == "verify_project_zip"
    )

    validated_hash = zip_report.get("sha256")

    current_hash = calculate_sha256(archive)

    if (
        not validated_hash
        or validated_hash != current_hash
    ):
        raise ValueError(
            "ZIP hash does not match MCP validation"
        )

    record = {
        "project_name": project_name,
        "passed": True,
        "sha256": validated_hash,
        "zip_size": archive.stat().st_size,
        "approved_at": datetime.now(
            timezone.utc
        ).isoformat(),
        "mcp_validation": report
    }

    APPROVAL_DIR.mkdir(
        parents=True,
        exist_ok=True,
        mode=0o700
    )

    temporary = approval.with_name(
        f".{uuid4().hex}.tmp"
    )

    try:

        temporary.write_text(
            json.dumps(record, indent=2),
            encoding="utf-8"
        )

        temporary.chmod(0o600)

        os.replace(temporary, approval)

    finally:

        temporary.unlink(missing_ok=True)

    return record


def is_approved(project_name):

    try:

        archive, approval = project_paths(
            project_name
        )

        if not archive.is_file():
            return False

        if not approval.is_file():
            return False

        record = json.loads(
            approval.read_text(encoding="utf-8")
        )

        return (
            record.get("project_name") == project_name
            and record.get("passed") is True
            and validation_passed(
                record.get("mcp_validation")
            )
            and record["mcp_validation"].get(
                "project_name"
            ) == project_name
            and any(
                item.get("tool") == "verify_project_zip"
                and item.get("sha256") == record.get("sha256")
                for item in record["mcp_validation"]["reports"]
            )
            and record.get("zip_size")
                == archive.stat().st_size
            and record.get("sha256")
                == calculate_sha256(archive)
        )

    except (
        OSError,
        ValueError,
        TypeError,
        AttributeError
    ):
        return False
