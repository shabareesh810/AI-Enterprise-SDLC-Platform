import asyncio
import json
import sys

from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


BASE_DIR = Path(__file__).resolve().parents[2]

from app.mcp.validation_policy import (
    VALIDATION_TOOLS,
    VALIDATION_TIMEOUT
)


def parse_tool_result(result):

    if result.isError:
        raise RuntimeError(
            f"MCP tool execution failed: {result.content}"
        )

    structured = getattr(
        result, "structuredContent", None
    )

    if isinstance(structured, dict):

        if "passed" in structured:
            return structured

        nested = structured.get("result")

        if isinstance(nested, dict):
            return nested

    for content in result.content:

        if content.type == "text":

            try:
                data = json.loads(content.text)

                if isinstance(data, dict):
                    return data

            except json.JSONDecodeError:
                continue

    raise ValueError("Invalid MCP tool response")


async def validate_project_async(project_name: str):

    parameters = StdioServerParameters(
        command=sys.executable,
        args=["-m", "app.mcp.server"],
        cwd=str(BASE_DIR)
    )

    reports = []
    archive_hash = None

    async with asyncio.timeout(VALIDATION_TIMEOUT):

        async with stdio_client(parameters) as streams:

            read_stream, write_stream = streams

            async with ClientSession(
                read_stream,
                write_stream
            ) as session:

                initialization = await session.initialize()

                print(
                    "MCP CONNECTION ESTABLISHED",
                    flush=True
                )

                print(
                    "Protocol version:",
                    initialization.protocolVersion
                )

                discovered = await session.list_tools()

                available = {
                    tool.name
                    for tool in discovered.tools
                }

                print(
                    "MCP tools discovered:",
                    len(available)
                )

                missing = (
                    set(VALIDATION_TOOLS) - available
                )

                if missing:
                    raise RuntimeError(
                        f"Missing MCP tools: {missing}"
                    )

                for name in VALIDATION_TOOLS:

                    arguments = {
                        "project_name": project_name
                    }

                    if name != "verify_project_zip":

                        if not archive_hash:
                            raise RuntimeError(
                                "Archive fingerprint missing"
                            )

                        arguments["expected_hash"] = archive_hash

                    response = await session.call_tool(
                        name,
                        arguments=arguments
                    )

                    report = parse_tool_result(response)

                    if not isinstance(
                        report.get("passed"), bool
                    ):
                        raise ValueError(
                            f"Invalid validation report: {name}"
                        )

                    if report.get("tool") != name:
                        raise ValueError(
                            f"Mismatched MCP tool report: {name}"
                        )

                    if report["passed"]:

                        if name == "verify_project_zip":

                            from app.mcp.archive_validator import (
                                ARCHIVE_POLICY_VERSION
                            )

                            archive_hash = report.get("sha256")

                            if (
                                not isinstance(archive_hash, str)
                                or len(archive_hash) != 64
                                or report.get("source_consistent")
                                    is not True
                                or report.get("archive_policy")
                                    != ARCHIVE_POLICY_VERSION
                            ):
                                raise ValueError(
                                    "Invalid archive verification"
                                )

                        elif (
                            report.get("archive_sha256")
                                != archive_hash
                            or report.get("validation_source")
                                != "verified_archive"
                            or report.get("archive_policy")
                                != ARCHIVE_POLICY_VERSION
                        ):
                            raise ValueError(
                                f"Archive binding failed: {name}"
                            )

                    reports.append(report)

                    status = (
                        "PASSED"
                        if report["passed"]
                        else "FAILED"
                    )

                    print(
                        f"[MCP TOOL] {name}: {status}",
                        flush=True
                    )

                    if not report["passed"]:
                        break

    passed = sum(
        report["passed"]
        for report in reports
    )

    return {
        "project_name": project_name,
        "archive_sha256": archive_hash,
        "transport": "stdio",
        "protocol_version": (
            initialization.protocolVersion
        ),
        "server": initialization.serverInfo.name,
        "tools_discovered": len(available),
        "tools_executed": len(reports),
        "tools_passed": passed,
        "tools_failed": len(reports) - passed,
        "passed": (
            len(reports) == len(VALIDATION_TOOLS)
            and passed == len(VALIDATION_TOOLS)
        ),
        "reports": reports
    }


def validate_project_with_mcp(project_name: str):

    return asyncio.run(
        validate_project_async(project_name)
    )
