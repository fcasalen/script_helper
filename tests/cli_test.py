import json
import runpy
import sys
from unittest.mock import MagicMock, Mock, call

from src.script_helper import cli as cli_module


def test_cli_prints_message_when_no_packages_found(monkeypatch):
    console = MagicMock()
    collect_packages = Mock(return_value={})
    build_package_panel = Mock()

    monkeypatch.setattr(sys, "argv", ["script_helper"])
    monkeypatch.setattr(cli_module, "Console", lambda: console)
    monkeypatch.setattr(cli_module, "collect_packages", collect_packages)
    monkeypatch.setattr(cli_module, "build_package_panel", build_package_panel)

    cli_module.cli()

    collect_packages.assert_called_once_with(emails=[], package_names=[])
    build_package_panel.assert_not_called()
    console.print.assert_called_once_with("No packages found matching the criteria.")


def test_cli_saves_json_and_renders_panels(monkeypatch, tmp_path):
    console = MagicMock()
    panel = object()
    packages = {"demo-package": {"Version": "1.0.0"}}
    collect_packages = Mock(return_value=packages)
    build_package_panel = Mock(return_value=panel)

    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(
        sys,
        "argv",
        ["script_helper", "--emails", "dev@example.com", "--save-json"],
    )
    monkeypatch.setattr(cli_module, "Console", lambda: console)
    monkeypatch.setattr(cli_module, "collect_packages", collect_packages)
    monkeypatch.setattr(cli_module, "build_package_panel", build_package_panel)

    cli_module.cli()

    collect_packages.assert_called_once_with(
        emails=["dev@example.com"], package_names=[]
    )
    build_package_panel.assert_called_once_with("demo-package", {"Version": "1.0.0"})
    assert (
        json.loads((tmp_path / "packages.json").read_text(encoding="utf-8")) == packages
    )
    assert console.print.call_args_list == [
        call("Results saved to packages.json"),
        call("Found 1 packages authored by emails: dev@example.com"),
        call(panel),
        call(),
    ]


def test_cli_module_runs_main_guard(monkeypatch):
    console = MagicMock()
    collect_packages = Mock(return_value={})
    build_package_panel = Mock()

    monkeypatch.setattr(sys, "argv", ["script_helper"])
    sys.modules.pop("src.script_helper.cli", None)
    monkeypatch.setattr("rich.console.Console", lambda: console)
    monkeypatch.setattr(
        "src.script_helper.main.collect_packages",
        collect_packages,
    )
    monkeypatch.setattr(
        "src.script_helper.utils.build_package_panel", build_package_panel
    )

    runpy.run_module("src.script_helper.cli", run_name="__main__")

    collect_packages.assert_called_once_with(emails=[], package_names=[])
    build_package_panel.assert_not_called()
    console.print.assert_called_once_with("No packages found matching the criteria.")


def test_cli_module_runs_with_packages(monkeypatch):
    metadata = {
        "Name": "demo-package",
        "Author-email": "Author@Example.com",
        "Version": "2.0.0",
        "Description": "package description",
    }
    console = MagicMock()
    collect_packages = Mock(return_value={"demo-package": metadata})
    build_package_panel = Mock()

    monkeypatch.setattr(
        sys, "argv", ["script_helper", "--package-names", "demo-package"]
    )
    sys.modules.pop("src.script_helper.cli", None)
    monkeypatch.setattr("rich.console.Console", lambda: console)
    monkeypatch.setattr(
        "src.script_helper.main.collect_packages",
        collect_packages,
    )
    monkeypatch.setattr(
        "src.script_helper.utils.build_package_panel", build_package_panel
    )

    runpy.run_module("src.script_helper.cli", run_name="__main__")

    collect_packages.assert_called_once_with(emails=[], package_names=["demo-package"])
    build_package_panel.assert_called_once_with("demo-package", metadata)
    assert console.print.call_args_list == [
        call("Found 1 packages with names: demo-package"),
        call(build_package_panel.return_value),
        call(),
    ]
