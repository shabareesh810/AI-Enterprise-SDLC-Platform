import re

from app.mcp.archive_validator import (
    ARCHIVE_POLICY_VERSION
)

VALIDATION_TOOLS = (
    "verify_project_zip",
    "validate_python_code",
    "validate_database_schema",
    "inspect_project_files",
    "validate_business_operations",
    "validate_backend_runtime",
    "validate_frontend_build"
)

EXPECTED_TOOLS = frozenset(VALIDATION_TOOLS)

REQUIRED_TOOL_COUNT = len(VALIDATION_TOOLS)

VALIDATION_TIMEOUT = 480


def validation_passed(report):

    if not isinstance(report, dict):
        return False

    reports = report.get("reports")

    if not isinstance(reports, list):
        return False

    if not all(
        isinstance(item, dict)
        for item in reports
    ):
        return False

    archive_hash = report.get("archive_sha256")

    if (
        not isinstance(archive_hash, str)
        or not re.fullmatch(r"[a-f0-9]{64}", archive_hash)
    ):
        return False

    for item in reports:

        if item.get("archive_policy") != ARCHIVE_POLICY_VERSION:
            return False

        if item.get("tool") == "verify_project_zip":

            if (
                item.get("source_consistent") is not True
                or item.get("sha256") != archive_hash
                or not isinstance(item.get("files"), int)
                or item["files"] <= 0
                or item.get("matched_files") != item["files"]
                or item.get("missing_files") != []
                or item.get("unexpected_files") != []
                or item.get("modified_files") != []
                or item.get("errors") != []
            ):
                return False

        else:

            if (
                item.get("archive_sha256") != archive_hash
                or item.get("validation_source")
                    != "verified_archive"
            ):
                return False

    return (
        report.get("passed") is True
        and report.get("tools_passed")
            == REQUIRED_TOOL_COUNT
        and report.get("tools_executed")
            == REQUIRED_TOOL_COUNT
        and report.get("tools_failed") == 0
        and len(reports) == REQUIRED_TOOL_COUNT
        and {
            item.get("tool")
            for item in reports
        } == EXPECTED_TOOLS
        and all(
            item.get("passed") is True
            for item in reports
        )
    )
