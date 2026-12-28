"""Update the pytest-homeassistant test dependency and release metadata."""

import argparse
import json
import os
import re
import sys
import urllib.request
from pathlib import Path

from packaging.specifiers import SpecifierSet
from packaging.version import Version

PACKAGE = "pytest-homeassistant"
PYPI_URL = "https://pypi.org/pypi/{path}/json"
BRANCH_PREFIX = "update/pytest-homeassistant-"
LOWER_BOUND_OPERATORS = (">=", "~=", "==")

PYPROJECT = Path("pyproject.toml")
MANIFEST = Path("custom_components/ics_calendar/manifest.json")
CONST = Path("custom_components/ics_calendar/const.py")
CHANGELOG = Path("CHANGELOG.md")

PIN_RE = re.compile(r"(pytest-homeassistant==)([^'\"\s]+)()")
REQUIRES_PYTHON_RE = re.compile(r'^(requires-python = ")([^"]+)(")$', re.M)
PROJECT_VERSION_RE = re.compile(r'^(version = ")([^"]+)(")$', re.M)
CONST_VERSION_RE = re.compile(r'^(VERSION = ")([^"]+)(")$', re.M)
MANIFEST_VERSION_RE = re.compile(r'("version":\s*")([^"]+)(")')
CHANGELOG_HEADER_RE = re.compile(r"^## (\S+)( \S+)?\n")


def fetch_json(path: str) -> dict:
    """Return PyPI JSON metadata.

    path: the package name, optionally followed by "/" and a version.
    """
    url = PYPI_URL.format(path=path)
    with urllib.request.urlopen(url, timeout=30) as response:  # nosec B310
        return json.load(response)


def latest_release(releases: dict) -> str:
    """Return the highest version that has at least one non-yanked file.

    releases: the "releases" mapping from PyPI JSON metadata.
    """
    available = [
        version
        for version, files in releases.items()
        if any(not file["yanked"] for file in files)
    ]
    return max(available, key=Version)


def find(pattern: re.Pattern, text: str, what: str) -> str:
    """Return the value captured by pattern's second group.

    pattern: a three-group pattern whose second group is the value.
    text: the text to search.
    what: a description of the value, for the error message.
    """
    match = pattern.search(text)
    if match is None:
        raise ValueError(f"{what} not found")
    return match.group(2)


def substitute(pattern: re.Pattern, text: str, value: str, what: str) -> str:
    """Return text with the first value captured by pattern replaced.

    pattern: a three-group pattern whose second group is the value.
    text: the text to change.
    value: the replacement value.
    what: a description of the value, for the error message.
    """
    new_text, count = pattern.subn(
        lambda match: match.group(1) + value + match.group(3), text, count=1
    )
    if count == 0:
        raise ValueError(f"{what} not found")
    return new_text


def lower_bound(specifiers: SpecifierSet) -> Version | None:
    """Return the highest lower bound in specifiers, or None if none.

    specifiers: the specifier set to inspect.
    """
    bounds = [
        Version(specifier.version)
        for specifier in specifiers
        if specifier.operator in LOWER_BOUND_OPERATORS
        and "*" not in specifier.version
    ]
    return max(bounds, default=None)


def required_python(project_spec: str, package_spec: str | None) -> str | None:
    """Return a new requires-python for the project, or None if unchanged.

    project_spec: the project's current requires-python.
    package_spec: the package's Requires-Python, or None if it has none.
    """
    if not package_spec:
        return None
    package = SpecifierSet(package_spec)
    floor = lower_bound(SpecifierSet(project_spec))
    if floor is not None and package.contains(floor, prereleases=True):
        return None
    new_floor = lower_bound(package)
    if new_floor is None or (floor is not None and new_floor <= floor):
        raise ValueError(
            f"cannot derive a Python range from {package_spec!r} "
            f"for {project_spec!r}"
        )
    return f">={new_floor},<{new_floor.major}.{new_floor.minor + 1}"


def update(root: Path, fetch) -> dict[str, str]:
    """Pin the latest pytest-homeassistant and return workflow outputs.

    root: the repository root.
    fetch: a callable returning PyPI JSON metadata for a path.
    """
    pyproject = root / PYPROJECT
    text = pyproject.read_text()
    old = find(PIN_RE, text, PACKAGE)
    new = latest_release(fetch(PACKAGE)["releases"])
    if Version(old) == Version(new):
        return {"changed": "false"}
    text = substitute(PIN_RE, text, new, PACKAGE)
    python = required_python(
        find(REQUIRES_PYTHON_RE, text, "requires-python"),
        fetch(f"{PACKAGE}/{new}")["info"]["requires_python"],
    )
    if python:
        text = substitute(REQUIRES_PYTHON_RE, text, python, "requires-python")
    pyproject.write_text(text)
    return {
        "changed": "true",
        "old": old,
        "new": new,
        "python": python or "",
        "branch": BRANCH_PREFIX + new,
    }


def next_patch(version: str) -> str:
    """Return version with its patch number incremented.

    version: the current version.
    """
    major, minor, micro = (Version(version).release + (0, 0))[:3]
    return f"{major}.{minor}.{micro + 1}"


def bump_version(root: Path) -> str:
    """Increment the patch version in every file that holds it.

    root: the repository root.
    Returns the new version.
    """
    pyproject = root / PYPROJECT
    text = pyproject.read_text()
    version = next_patch(find(PROJECT_VERSION_RE, text, "project version"))
    for path, pattern in (
        (PYPROJECT, PROJECT_VERSION_RE),
        (MANIFEST, MANIFEST_VERSION_RE),
        (CONST, CONST_VERSION_RE),
    ):
        file = root / path
        file.write_text(
            substitute(pattern, file.read_text(), version, f"{path} version")
        )
    return version


def changelog_lines(old: str, new: str, python: str) -> list[str]:
    """Return CHANGELOG entry lines describing the update.

    old: the previous pytest-homeassistant version.
    new: the new pytest-homeassistant version.
    python: the new requires-python, or empty if unchanged.
    """
    lines = [f"- Updated pytest-homeassistant from {old} to {new} for tests"]
    if python:
        lines.append(f"- Updated required Python version to {python}")
    return lines


def release(root: Path, old: str, new: str, python: str) -> str:
    """Record the update in CHANGELOG, bumping the version if released.

    An undated top CHANGELOG entry is unreleased and receives the lines;
    otherwise the patch version is bumped and a new undated entry added.
    root: the repository root.
    old: the previous pytest-homeassistant version.
    new: the new pytest-homeassistant version.
    python: the new requires-python, or empty if unchanged.
    Returns the project version the entry belongs to.
    """
    changelog = root / CHANGELOG
    text = changelog.read_text()
    lines = changelog_lines(old, new, python)
    entries = "".join(f"{line}\n" for line in lines)
    header = CHANGELOG_HEADER_RE.match(text)
    if header and header.group(2) is None:
        end = header.end()
        changelog.write_text(text[:end] + entries + text[end:])
        return header.group(1)
    version = bump_version(root)
    changelog.write_text(f"## {version}\n{entries}\n{text}")
    return version


def write_outputs(outputs: dict[str, str]) -> None:
    """Write outputs for GitHub Actions, or to stdout outside Actions.

    outputs: the output names and values.
    """
    lines = "".join(f"{name}={value}\n" for name, value in outputs.items())
    output_file = os.environ.get("GITHUB_OUTPUT")
    if output_file:
        with open(output_file, "a", encoding="utf-8") as file:
            file.write(lines)
    else:
        sys.stdout.write(lines)


def main(argv: list[str] | None = None) -> int:
    """Run the requested command.

    argv: the command-line arguments, or None for sys.argv.
    Returns the process exit status.
    """
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("update", help="pin the latest pytest-homeassistant")
    release_parser = commands.add_parser(
        "release", help="bump the version and add a CHANGELOG entry"
    )
    release_parser.add_argument("--old", required=True)
    release_parser.add_argument("--new", required=True)
    release_parser.add_argument("--python", default="")
    args = parser.parse_args(argv)
    if args.command == "update":
        outputs = update(Path.cwd(), fetch_json)
    else:
        version = release(Path.cwd(), args.old, args.new, args.python)
        outputs = {"version": version}
    write_outputs(outputs)
    return 0


if __name__ == "__main__":
    sys.exit(main())
