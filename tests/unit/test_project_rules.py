"""Rules of the repository that are easy to break by accident."""

import ast
import sys
import tomllib
from collections.abc import Iterator
from pathlib import Path

import pytest

ROOT = Path(__file__).parents[2]
CLIENT = tomllib.loads((ROOT / "apps/client/pyproject.toml").read_text(encoding="utf-8"))
WORKSPACE = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))


def source_files(*folders: str) -> list[Path]:
    return [
        path
        for folder in folders
        for path in sorted((ROOT / folder).rglob("*.py"))
        if not {"build", ".venv"} & set(path.relative_to(ROOT).parts)
    ]


def imported_modules(path: Path) -> Iterator[str]:
    for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
        if isinstance(node, ast.Import):
            yield from (alias.name.partition(".")[0] for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
            yield node.module.partition(".")[0]


@pytest.mark.parametrize("path", source_files("packages/core"), ids=lambda path: path.name)
def test_core_uses_only_the_standard_library_and_fsrs(path: Path) -> None:
    allowed = set(sys.stdlib_module_names) - {"sqlite3", "socket", "ssl", "http", "urllib"}

    assert set(imported_modules(path)) <= allowed | {"fsrs", "trasa_core"}


@pytest.mark.parametrize("path", source_files("packages/core"), ids=lambda path: path.name)
def test_core_gets_time_and_randomness_from_the_caller(path: Path) -> None:
    tree = ast.parse(path.read_text(encoding="utf-8"))
    forbidden = {"now", "utcnow", "today", "monotonic", "time_ns", "perf_counter"}
    calls = {
        node.func.attr
        for node in ast.walk(tree)
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
    }

    assert not calls & forbidden
    assert not {"random", "secrets", "time"} & set(imported_modules(path))


def test_sql_lives_only_in_the_storage_package() -> None:
    users = {
        path.relative_to(ROOT).parts[:2]
        for path in source_files("apps", "packages", "tools")
        if "sqlite3" in imported_modules(path)
    }

    assert users == {("packages", "storage")}


def test_the_application_uses_the_versions_that_were_tested() -> None:
    """`flet build` reads the application's list, the tests run with uv.lock."""
    lock = tomllib.loads((ROOT / "uv.lock").read_text(encoding="utf-8"))
    locked = {package["name"]: package.get("version") for package in lock["package"]}
    libraries = [
        name for name in CLIENT["project"]["dependencies"] if not name.startswith("trasa-")
    ]

    assert libraries
    for library in libraries:
        name, separator, version = library.partition("==")
        assert separator, f"{library}: potrzebna dokładna wersja"
        assert locked[name] == version


def test_all_parts_use_one_version_and_one_python() -> None:
    projects = [
        tomllib.loads(path.read_text(encoding="utf-8"))["project"]
        for folder in (".", "apps/*", "packages/*")
        for path in ROOT.glob(f"{folder}/pyproject.toml")
    ]

    assert {project["requires-python"] for project in projects} == {"==3.13.*"}
    assert {project["version"] for project in projects} == {WORKSPACE["project"]["version"]}


def test_names_that_decide_where_the_data_is_stored() -> None:
    """After a change of any of these names the application starts with an empty database."""
    names = {key: CLIENT["tool"]["flet"][key] for key in ("bundle_id", "company", "product")}

    assert names == {
        "bundle_id": "io.github.shaggymain.trasa",
        "company": "ShaggyMain",
        "product": "Trasa",
    }


def test_the_installer_updates_the_application_it_installed_before() -> None:
    """With another name Windows would show a second Trasa next to the old one."""
    script = (ROOT / "apps/client/installer.iss").read_text(encoding="utf-8").splitlines()

    assert f"AppId={CLIENT['tool']['flet']['bundle_id']}" in script
    assert f'#define AppExe "{CLIENT["tool"]["flet"]["artifact"]}.exe"' in script
