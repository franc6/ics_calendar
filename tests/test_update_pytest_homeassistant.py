"""Test .github/scripts/update_pytest_homeassistant.py."""

import importlib.util
import io
from pathlib import Path

import pytest
from packaging.specifiers import SpecifierSet
from packaging.version import Version

SCRIPT = (
    Path(__file__).parents[1]
    / ".github"
    / "scripts"
    / "update_pytest_homeassistant.py"
)
_spec = importlib.util.spec_from_file_location("update_pha", SCRIPT)
uph = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(uph)

# Versions are fake so releases never require updating these tests.
PYPROJECT = """[project]
name = "ics_calendar"
version = "1.2.3"
requires-python = ">=3.14.2,<3.15"

[project.optional-dependencies]
tests = [
    'pytest',
    'pytest-homeassistant==1900.11.0',
]

[tool.pylint.main]
py-version = "3.10"
"""
MANIFEST = """{
    "domain": "ics_calendar",
    "version": "1.2.3"
}
"""
CONST = '''"""Constants for ics_calendar platform."""

VERSION = "1.2.3"
DOMAIN = "ics_calendar"
'''
RELEASED_CHANGELOG = "## 1.2.3 1900/01/01\n- Fixed things\n"
UNRELEASED_CHANGELOG = "## 1.2.4\n- Fixed more things\n\n" + RELEASED_CHANGELOG


def _file(yanked: bool) -> dict:
    """Return a PyPI file entry.

    yanked: whether the file is yanked.
    """
    return {"yanked": yanked}


def _fetcher(releases: dict, requires_python: str | None):
    """Return a fake PyPI fetch callable.

    releases: the "releases" mapping to serve for the package.
    requires_python: the Requires-Python to serve for any version.
    """

    def fetch(path: str) -> dict:
        if "/" in path:
            return {"info": {"requires_python": requires_python}}
        return {"releases": releases}

    return fetch


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    """Return a repository root holding the files the script edits."""
    files = {
        uph.PYPROJECT: PYPROJECT,
        uph.MANIFEST: MANIFEST,
        uph.CONST: CONST,
        uph.CHANGELOG: RELEASED_CHANGELOG,
    }
    for path, content in files.items():
        (tmp_path / path).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / path).write_text(content)
    return tmp_path


class TestFetchJson:
    """Test fetch_json."""

    def test_reads_pypi_json(self, monkeypatch) -> None:
        """Test that the PyPI JSON URL for the path is fetched and parsed."""
        # Arrange
        requested = []

        def urlopen(url: str, timeout: int) -> io.BytesIO:
            requested.append((url, timeout))
            return io.BytesIO(b'{"info": {}}')

        monkeypatch.setattr(uph.urllib.request, "urlopen", urlopen)

        # Act
        result = uph.fetch_json("pytest-homeassistant/1900.11.0")

        # Assert
        assert result == {"info": {}}
        assert requested == [
            ("https://pypi.org/pypi/pytest-homeassistant/1900.11.0/json", 30)
        ]


class TestLatestRelease:
    """Test latest_release."""

    def test_picks_highest_including_prerelease(self) -> None:
        """Test that a beta newer than every stable release is chosen."""
        # Arrange
        releases = {
            "1900.11.0": [_file(False)],
            "1900.12.0b1": [_file(False)],
            "1900.9.0": [_file(False)],
        }

        # Act
        result = uph.latest_release(releases)

        # Assert
        assert result == "1900.12.0b1"

    def test_skips_fully_yanked_and_empty(self) -> None:
        """Test that versions without an installable file are skipped."""
        # Arrange
        releases = {
            "1900.11.0": [_file(True), _file(False)],
            "1900.12.0": [_file(True)],
            "1900.13.0": [],
        }

        # Act
        result = uph.latest_release(releases)

        # Assert
        assert result == "1900.11.0"


class TestFindAndSubstitute:
    """Test find and substitute."""

    def test_find_raises_when_missing(self) -> None:
        """Test that a missing value raises ValueError."""
        # Act / Assert
        with pytest.raises(ValueError, match="requires-python not found"):
            uph.find(uph.REQUIRES_PYTHON_RE, "", "requires-python")

    def test_substitute_raises_when_missing(self) -> None:
        """Test that substituting a missing value raises ValueError."""
        # Act / Assert
        with pytest.raises(ValueError, match="VERSION not found"):
            uph.substitute(uph.CONST_VERSION_RE, "", "1.0.0", "VERSION")

    def test_substitute_replaces_only_first(self) -> None:
        """Test that only the first occurrence is replaced."""
        # Arrange
        text = 'VERSION = "1.0.0"\nVERSION = "1.0.0"\n'

        # Act
        result = uph.substitute(uph.CONST_VERSION_RE, text, "2.0.0", "V")

        # Assert
        assert result == 'VERSION = "2.0.0"\nVERSION = "1.0.0"\n'


class TestLowerBound:
    """Test lower_bound."""

    def test_returns_highest_lower_bound(self) -> None:
        """Test that the highest of several lower bounds is returned."""
        # Act
        result = uph.lower_bound(SpecifierSet(">=3.13,~=3.14.1,<3.16"))

        # Assert
        assert result == Version("3.14.1")

    def test_ignores_wildcards_and_upper_bounds(self) -> None:
        """Test that wildcard and upper-bound specifiers are ignored."""
        # Act
        result = uph.lower_bound(SpecifierSet("==3.*,<3.16"))

        # Assert
        assert result is None


class TestRequiredPython:
    """Test required_python."""

    @pytest.mark.parametrize("package_spec", [None, "", ">=3.13.2"])
    def test_unchanged_when_compatible(self, package_spec) -> None:
        """Test that no change is needed when the floor is still allowed."""
        # Act
        result = uph.required_python(">=3.14.2,<3.15", package_spec)

        # Assert
        assert result is None

    def test_raises_floor_to_package_minimum(self) -> None:
        """Test that the floor and minor cap follow the package minimum."""
        # Act
        result = uph.required_python(">=3.14.2,<3.15", ">=3.15.1")

        # Assert
        assert result == ">=3.15.1,<3.16"

    def test_raises_without_package_lower_bound(self) -> None:
        """Test that an excluding spec with no lower bound raises."""
        # Act / Assert
        with pytest.raises(ValueError, match="cannot derive"):
            uph.required_python(">=3.14.2,<3.15", "!=3.14.2")

    def test_raises_when_package_needs_older_python(self) -> None:
        """Test that a package capped below the floor raises."""
        # Act / Assert
        with pytest.raises(ValueError, match="cannot derive"):
            uph.required_python(">=3.14.2,<3.15", ">=3.13,<3.14")

    def test_project_without_floor_takes_package_floor(self) -> None:
        """Test that a project without a floor takes the package's."""
        # Act
        result = uph.required_python("<3.15", ">=3.14.2")

        # Assert
        assert result == ">=3.14.2,<3.15"


class TestUpdate:
    """Test update."""

    def test_unchanged_when_already_latest(self, repo: Path) -> None:
        """Test that nothing is written when the pin is already latest."""
        # Arrange
        fetch = _fetcher({"1900.11.0": [_file(False)]}, ">=3.14")

        # Act
        result = uph.update(repo, fetch)

        # Assert
        assert result == {"changed": "false"}
        assert (repo / uph.PYPROJECT).read_text() == PYPROJECT

    def test_pins_latest_without_python_change(self, repo: Path) -> None:
        """Test that the pin is replaced and outputs describe it."""
        # Arrange
        fetch = _fetcher({"1900.12.0b1": [_file(False)]}, ">=3.14")

        # Act
        result = uph.update(repo, fetch)

        # Assert
        assert result == {
            "changed": "true",
            "old": "1900.11.0",
            "new": "1900.12.0b1",
            "python": "",
            "branch": "update/pytest-homeassistant-1900.12.0b1",
        }
        assert (repo / uph.PYPROJECT).read_text() == PYPROJECT.replace(
            "==1900.11.0", "==1900.12.0b1"
        )

    def test_pins_latest_with_python_change(self, repo: Path) -> None:
        """Test that requires-python is raised when the package needs it."""
        # Arrange
        fetch = _fetcher({"1901.1.0": [_file(False)]}, ">=3.15")

        # Act
        result = uph.update(repo, fetch)

        # Assert
        assert result["python"] == ">=3.15,<3.16"
        assert (repo / uph.PYPROJECT).read_text() == PYPROJECT.replace(
            "==1900.11.0", "==1901.1.0"
        ).replace('">=3.14.2,<3.15"', '">=3.15,<3.16"')


class TestNextPatch:
    """Test next_patch."""

    @pytest.mark.parametrize(
        ("version", "expected"),
        [("1.2.3", "1.2.4"), ("1.2", "1.2.1"), ("1", "1.0.1")],
    )
    def test_increments_patch(self, version: str, expected: str) -> None:
        """Test that the patch number is incremented."""
        # Act
        result = uph.next_patch(version)

        # Assert
        assert result == expected


class TestRelease:
    """Test release."""

    def test_bumps_version_after_released_entry(self, repo: Path) -> None:
        """Test that a released top entry gets a new undated entry above."""
        # Act
        result = uph.release(repo, "1900.11.0", "1901.1.0", ">=3.15,<3.16")

        # Assert
        assert result == "1.2.4"
        assert (repo / uph.CHANGELOG).read_text() == (
            "## 1.2.4\n"
            "- Updated pytest-homeassistant from 1900.11.0 to 1901.1.0"
            " for tests\n"
            "- Updated required Python version to >=3.15,<3.16\n"
            "\n" + RELEASED_CHANGELOG
        )
        assert 'version = "1.2.4"' in (repo / uph.PYPROJECT).read_text()
        assert '"version": "1.2.4"' in (repo / uph.MANIFEST).read_text()
        assert 'VERSION = "1.2.4"' in (repo / uph.CONST).read_text()

    def test_appends_to_unreleased_entry(self, repo: Path) -> None:
        """Test that an undated top entry is extended without a bump."""
        # Arrange
        (repo / uph.CHANGELOG).write_text(UNRELEASED_CHANGELOG)

        # Act
        result = uph.release(repo, "1900.11.0", "1900.12.0", "")

        # Assert
        assert result == "1.2.4"
        assert (repo / uph.CHANGELOG).read_text() == (
            "## 1.2.4\n"
            "- Updated pytest-homeassistant from 1900.11.0 to 1900.12.0"
            " for tests\n"
            "- Fixed more things\n\n" + RELEASED_CHANGELOG
        )
        assert (repo / uph.PYPROJECT).read_text() == PYPROJECT


class TestWriteOutputs:
    """Test write_outputs."""

    def test_appends_to_github_output(self, tmp_path, monkeypatch) -> None:
        """Test that outputs are appended to the GITHUB_OUTPUT file."""
        # Arrange
        output = tmp_path / "output"
        output.write_text("earlier=1\n")
        monkeypatch.setenv("GITHUB_OUTPUT", str(output))

        # Act
        uph.write_outputs({"a": "1", "b": ""})

        # Assert
        assert output.read_text() == "earlier=1\na=1\nb=\n"

    def test_prints_without_github_output(self, monkeypatch, capsys) -> None:
        """Test that outputs go to stdout outside GitHub Actions."""
        # Arrange
        monkeypatch.delenv("GITHUB_OUTPUT", raising=False)

        # Act
        uph.write_outputs({"a": "1"})

        # Assert
        assert capsys.readouterr().out == "a=1\n"


class TestMain:
    """Test main."""

    def test_update_command(self, repo, monkeypatch, capsys) -> None:
        """Test that the update command pins the latest from PyPI."""
        # Arrange
        monkeypatch.chdir(repo)
        monkeypatch.delenv("GITHUB_OUTPUT", raising=False)
        monkeypatch.setattr(
            uph, "fetch_json", _fetcher({"1900.11.0": [_file(False)]}, None)
        )

        # Act
        status = uph.main(["update"])

        # Assert
        assert status == 0
        assert capsys.readouterr().out == "changed=false\n"

    def test_release_command(self, repo, monkeypatch, capsys) -> None:
        """Test that the release command reports the entry's version."""
        # Arrange
        monkeypatch.chdir(repo)
        monkeypatch.delenv("GITHUB_OUTPUT", raising=False)

        # Act
        status = uph.main(["release", "--old", "1", "--new", "2"])

        # Assert
        assert status == 0
        assert capsys.readouterr().out == "version=1.2.4\n"
