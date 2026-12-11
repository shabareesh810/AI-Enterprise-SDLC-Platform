import os
import shutil
import signal
import subprocess
import sys
import tempfile
import time
import xml.etree.ElementTree as ET

from pathlib import Path


EXCLUDED = {
    "venv",
    ".venv",
    "node_modules",
    "__pycache__",
    ".pytest_cache",
    ".git",
    "dist",
    ".DS_Store"
}


def ignore_files(directory, names):

    return [
        name for name in names
        if name in EXCLUDED
        or name.startswith(".env")
        or name.endswith(
            (".db", ".sqlite", ".sqlite3", ".pyc",
             ".db-wal", ".db-shm", ".db-journal")
        )
    ]


def copy_source(source, destination):

    for current, directories, files in os.walk(source):

        ignored = set(
            ignore_files(current, directories + files)
        )

        directories[:] = [
            name for name in directories
            if name not in ignored
        ]

        for name in directories + files:

            if name in ignored:
                continue

            path = Path(current) / name

            if path.is_symlink():
                raise ValueError(
                    "Symbolic links are not supported"
                )

    shutil.copytree(
        source,
        destination,
        ignore=ignore_files
    )


def runtime_environment(workspace):

    home = workspace / "home"
    home.mkdir(exist_ok=True)

    temp = workspace / "tmp"
    temp.mkdir(exist_ok=True)

    return {
        "PATH": os.environ.get("PATH", os.defpath),
        "HOME": str(home),
        "TMPDIR": str(temp),
        "LANG": "en_US.UTF-8",
        "PYTHONNOUSERSITE": "1",
        "PYTHONDONTWRITEBYTECODE": "1",
        "PYTEST_DISABLE_PLUGIN_AUTOLOAD": "1",
        "CI": "true",
        "NPM_CONFIG_CACHE": str(home / ".npm"),
        "NPM_CONFIG_USERCONFIG": str(home / ".npmrc"),
        "NPM_CONFIG_IGNORE_SCRIPTS": "true",
        "NPM_CONFIG_AUDIT": "false",
        "NPM_CONFIG_FUND": "false"
    }


def run_command(command, cwd, env, timeout):

    started = time.monotonic()

    with tempfile.TemporaryFile(mode="w+b") as log:

        process = subprocess.Popen(
            command,
            cwd=str(cwd),
            env=env,
            stdout=log,
            stderr=subprocess.STDOUT,
            start_new_session=True
        )

        timed_out = False

        try:

            process.wait(timeout=timeout)

        except subprocess.TimeoutExpired:

            timed_out = True

            try:
                os.killpg(process.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass

            process.wait()

        log.seek(0, os.SEEK_END)

        size = log.tell()

        log.seek(max(0, size - 6000))

        output = log.read().decode(
            "utf-8", errors="replace"
        )

    return {
        "passed": (
            process.returncode == 0
            and not timed_out
        ),
        "exit_code": process.returncode,
        "timed_out": timed_out,
        "duration_seconds": round(
            time.monotonic() - started, 2
        ),
        "output": output
    }


def validate_backend(root):

    report = {
        "tool": "validate_backend_runtime",
        "passed": False,
        "tests_total": 0,
        "tests_passed": 0,
        "tests_failed": 0,
        "tests_skipped": 0,
        "errors": []
    }

    started = time.monotonic()

    try:

        with tempfile.TemporaryDirectory(
            prefix="sdlc_backend_"
        ) as directory:

            workspace = Path(directory)

            backend = workspace / "backend"

            copy_source(
                root / "backend",
                backend
            )

            env = runtime_environment(workspace)

            env["DATABASE_URL"] = (
                "sqlite:///" +
                str(workspace / "validation.db")
            )

            xml_path = workspace / "pytest_results.xml"

            execution = run_command(
                [
                    sys.executable,
                    "-m",
                    "pytest",
                    "tests/test_api.py",
                    "-q",
                    "--junitxml",
                    str(xml_path)
                ],
                backend,
                env,
                timeout=90
            )

            report["execution"] = execution

            if xml_path.is_file():

                tree = ET.parse(xml_path)

                suites = tree.getroot()

                if suites.tag == "testsuite":
                    suites = [suites]
                else:
                    suites = suites.findall("testsuite")

                total = 0
                failed = 0
                skipped = 0

                for suite in suites:

                    total += int(
                        suite.get("tests", 0)
                    )

                    failed += int(
                        suite.get("failures", 0)
                    )

                    failed += int(
                        suite.get("errors", 0)
                    )

                    skipped += int(
                        suite.get("skipped", 0)
                    )

                report.update({
                    "tests_total": total,
                    "tests_passed": (
                        total - failed - skipped
                    ),
                    "tests_failed": failed,
                    "tests_skipped": skipped
                })

            else:

                report["errors"].append(
                    "Missing pytest result report"
                )

            if not execution["passed"]:

                report["errors"].append(
                    "Backend test execution failed"
                )

            if report["tests_passed"] < 2:

                report["errors"].append(
                    "Insufficient successful smoke tests"
                )

            if report["tests_skipped"]:

                report["errors"].append(
                    "Required smoke tests were skipped"
                )

            report["passed"] = (
                execution["passed"]
                and report["tests_failed"] == 0
                and report["tests_skipped"] == 0
                and report["tests_passed"] >= 2
                and not report["errors"]
            )

    except Exception as exc:

        report["errors"].append(str(exc))

    report["duration_seconds"] = round(
        time.monotonic() - started, 2
    )

    return report


def validate_frontend(root):

    report = {
        "tool": "validate_frontend_build",
        "passed": False,
        "dependencies_installed": False,
        "build_completed": False,
        "build_files": 0,
        "errors": []
    }

    started = time.monotonic()

    try:

        npm = shutil.which("npm")

        if not npm:
            raise RuntimeError("npm is not installed")

        with tempfile.TemporaryDirectory(
            prefix="sdlc_frontend_"
        ) as directory:

            workspace = Path(directory)

            frontend = workspace / "frontend"

            copy_source(
                root / "frontend",
                frontend
            )

            env = runtime_environment(workspace)

            install_mode = (
                "ci"
                if (frontend / "package-lock.json").is_file()
                else "install"
            )

            install = run_command(
                [
                    npm,
                    install_mode,
                    "--ignore-scripts",
                    "--no-audit",
                    "--no-fund"
                ],
                frontend,
                env,
                timeout=180
            )

            report["installation"] = install

            report["dependencies_installed"] = (
                install["passed"]
            )

            if not install["passed"]:

                report["errors"].append(
                    "Frontend dependency installation failed"
                )

            else:

                vite = (
                    frontend /
                    "node_modules/vite/bin/vite.js"
                )

                node = shutil.which("node")

                if not node or not vite.is_file():
                    raise RuntimeError(
                        "Vite runtime not available"
                    )

                build = run_command(
                    [node, str(vite), "build"],
                    frontend,
                    env,
                    timeout=90
                )

                report["build"] = build

                dist = frontend / "dist"

                report["build_completed"] = (
                    build["passed"]
                    and (dist / "index.html").is_file()
                )

                if dist.is_dir():

                    report["build_files"] = sum(
                        path.is_file()
                        for path in dist.rglob("*")
                    )

                if not report["build_completed"]:

                    report["errors"].append(
                        "Frontend production build failed"
                    )

            report["passed"] = (
                report["dependencies_installed"]
                and report["build_completed"]
                and report["build_files"] > 0
                and not report["errors"]
            )

    except Exception as exc:

        report["errors"].append(str(exc))

    report["duration_seconds"] = round(
        time.monotonic() - started, 2
    )

    return report
