import hashlib
import io
import re
import stat
import zipfile

from pathlib import Path


MAX_ARCHIVE_SIZE = 100 * 1024 * 1024
MAX_EXTRACTED_SIZE = 100 * 1024 * 1024
MAX_FILES = 2000

ARCHIVE_POLICY_VERSION = "4.2-archive-v1"

FORBIDDEN_NAMES = {
    ".git",
    ".venv",
    "venv",
    "node_modules",
    "__pycache__",
    ".pytest_cache",
    ".DS_Store",
    "dist"
}


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def validate_relative_path(name):

    if not isinstance(name, str) or not name:
        raise ValueError("Empty archive path")

    if "\\" in name or ":" in name:
        raise ValueError(f"Unsafe path: {name}")

    if any(ord(char) < 32 for char in name):
        raise ValueError("Control character in path")

    parts = name.split("/")

    if any(
        part in ("", ".", "..")
        for part in parts
    ):
        raise ValueError(f"Unsafe path: {name}")

    for part in parts:

        if part in FORBIDDEN_NAMES:
            raise ValueError(
                f"Forbidden archive content: {name}"
            )

        if (
            part.startswith(".env")
            and part != ".env.example"
        ):
            raise ValueError(
                f"Environment file rejected: {name}"
            )

        if part.endswith((
            ".db",
            ".sqlite",
            ".sqlite3",
            ".pyc",
            ".db-wal",
            ".db-shm",
            ".db-journal"
        )):
            raise ValueError(
                f"Runtime artifact rejected: {name}"
            )

    return name


def source_manifest(root):

    root = Path(root)

    if root.is_symlink() or not root.is_dir():
        raise ValueError("Invalid project directory")

    manifest = {}
    normalized = set()
    total_size = 0

    for path in sorted(root.rglob("*")):

        if path.is_symlink():
            raise ValueError(
                f"Symbolic link rejected: {path.name}"
            )

        relative = path.relative_to(root).as_posix()

        validate_relative_path(relative)

        if path.is_dir():
            continue

        if not path.is_file():
            raise ValueError(
                f"Unsupported source file: {relative}"
            )

        key = relative.casefold()

        if key in normalized:
            raise ValueError(
                f"Conflicting source path: {relative}"
            )

        normalized.add(key)

        total_size += path.stat().st_size

        if total_size > MAX_EXTRACTED_SIZE:
            raise ValueError("Source size limit exceeded")

        if len(manifest) >= MAX_FILES:
            raise ValueError("Source file limit exceeded")

        manifest[relative] = sha256(path.read_bytes())

    if not manifest:
        raise ValueError("Empty project directory")

    return manifest


def read_verified_archive(archive, project_name):

    if not re.fullmatch(
        r"[A-Za-z0-9_-]+", project_name
    ):
        raise ValueError("Invalid project name")

    archive = Path(archive)

    if archive.is_symlink() or not archive.is_file():
        raise ValueError("Invalid ZIP archive")

    with archive.open("rb") as stream:
        raw = stream.read(MAX_ARCHIVE_SIZE + 1)

    if len(raw) > MAX_ARCHIVE_SIZE:
        raise ValueError("ZIP size limit exceeded")

    archive_hash = sha256(raw)

    contents = {}
    manifest = {}
    normalized = set()

    with zipfile.ZipFile(io.BytesIO(raw)) as package:

        members = package.infolist()

        if not members:
            raise ValueError("Empty ZIP archive")

        if len(members) > MAX_FILES:
            raise ValueError("ZIP file limit exceeded")

        total_size = sum(
            item.file_size for item in members
        )

        if total_size > MAX_EXTRACTED_SIZE:
            raise ValueError(
                "Extracted size limit exceeded"
            )

        prefix = project_name + "/"

        for member in members:

            name = member.filename

            if not name.startswith(prefix):
                raise ValueError(
                    f"Unexpected archive root: {name}"
                )

            relative = name[len(prefix):]

            if member.is_dir():
                raise ValueError(
                    "Explicit directory entries are not supported"
                )

            validate_relative_path(relative)

            mode = member.external_attr >> 16
            file_type = stat.S_IFMT(mode)

            if file_type not in (0, stat.S_IFREG):
                raise ValueError(
                    f"Unsupported ZIP file type: {relative}"
                )

            if member.flag_bits & 1:
                raise ValueError(
                    "Encrypted archive entries are not supported"
                )

            key = relative.casefold()

            if key in normalized:
                raise ValueError(
                    f"Duplicate archive path: {relative}"
                )

            normalized.add(key)

            data = package.read(member)

            if len(data) != member.file_size:
                raise ValueError(
                    f"Incorrect file size: {relative}"
                )

            contents[relative] = data
            manifest[relative] = sha256(data)

    for relative in manifest:

        for parent in Path(relative).parents:

            if parent == Path("."):
                continue

            if parent.as_posix().casefold() in normalized:
                raise ValueError(
                    f"File and directory conflict: {relative}"
                )

    return {
        "sha256": archive_hash,
        "zip_size": len(raw),
        "manifest": manifest,
        "contents": contents
    }


def verify_archive_consistency(root, archive, project_name):

    report = {
        "tool": "verify_project_zip",
        "passed": False,
        "archive_policy": ARCHIVE_POLICY_VERSION,
        "source_consistent": False,
        "files": 0,
        "matched_files": 0,
        "missing_files": [],
        "unexpected_files": [],
        "modified_files": [],
        "errors": []
    }

    try:

        source = source_manifest(root)

        verified = read_verified_archive(
            archive,
            project_name
        )

        archived = verified["manifest"]

        missing = sorted(
            set(source) - set(archived)
        )

        unexpected = sorted(
            set(archived) - set(source)
        )

        modified = sorted(
            name
            for name in set(source) & set(archived)
            if source[name] != archived[name]
        )

        matched = sum(
            source[name] == archived[name]
            for name in set(source) & set(archived)
        )

        report.update({
            "sha256": verified["sha256"],
            "zip_size": verified["zip_size"],
            "files": len(archived),
            "matched_files": matched,
            "missing_files": missing,
            "unexpected_files": unexpected,
            "modified_files": modified
        })

        if missing:
            report["errors"].append(
                "Source files missing from archive"
            )

        if unexpected:
            report["errors"].append(
                "Unexpected archive files"
            )

        if modified:
            report["errors"].append(
                "Archived source content differs"
            )

        report["source_consistent"] = (
            not report["errors"]
        )

        report["passed"] = (
            report["source_consistent"]
            and matched > 0
        )

    except Exception as exc:

        report["errors"].append(str(exc))

    return report


def extract_verified_archive(
    archive,
    project_name,
    destination,
    expected_hash
):

    verified = read_verified_archive(
        archive,
        project_name
    )

    if verified["sha256"] != expected_hash:
        raise ValueError(
            "Archive fingerprint mismatch"
        )

    destination = Path(destination)

    destination.mkdir(
        parents=True,
        exist_ok=False
    )

    for relative, data in verified["contents"].items():

        target = destination / relative

        target.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        with target.open("xb") as stream:
            stream.write(data)

    if source_manifest(destination) != verified["manifest"]:
        raise ValueError(
            "Extracted source verification failed"
        )

    return verified["sha256"]
