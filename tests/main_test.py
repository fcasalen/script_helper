from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from src.script_helper.main import collect_packages


def test_collect_packages_requires_string_emails():
    with pytest.raises(AssertionError, match="All target emails must be strings"):
        collect_packages([123])


def test_collect_packages_requires_valid_email_addresses():
    with pytest.raises(
        AssertionError, match="All target emails must be valid email addresses"
    ):
        collect_packages(["invalid-email"])


def test_collect_packages_enriches_metadata_with_utils(monkeypatch):
    metadata = {
        "Name": "demo-package",
        "Author-email": "Author@Example.com",
        "Version": "2.0.0",
        "Description": "package description",
    }
    distribution = SimpleNamespace(
        metadata=metadata,
        entry_points=[
            SimpleNamespace(group="console_scripts", name="demo", value="demo:main")
        ],
    )
    extract_code_blocks = Mock(
        return_value=[
            {"language": "python", "code": "raw python"},
            {"language": "bash", "code": "raw bash"},
        ]
    )
    filter_usage_lines = Mock(side_effect=["filtered python", ""])

    monkeypatch.setattr("src.script_helper.main.distributions", lambda: [distribution])
    monkeypatch.setattr(
        "src.script_helper.main.utils.extract_code_blocks", extract_code_blocks
    )
    monkeypatch.setattr(
        "src.script_helper.main.utils.filter_usage_lines", filter_usage_lines
    )

    packages = collect_packages()

    extract_code_blocks.assert_called_once_with("package description")
    assert filter_usage_lines.call_args_list == [
        (("raw python",), {}),
        (("raw bash",), {}),
    ]
    assert packages == {
        "demo-package": {
            "Name": "demo-package",
            "Author-email": "Author@Example.com",
            "Version": "2.0.0",
            "Description": "package description",
            "entry_points": ["console_scripts: demo = demo:main"],
            "usage_examples": [{"language": "python", "code": "filtered python"}],
        }
    }


def test_collect_packages_filters_by_email_and_handles_entry_point_errors(monkeypatch):
    skipped_distribution = SimpleNamespace(
        metadata={
            "Name": "skip-me",
            "Author-email": "skip@example.com",
            "Description": "skip",
        },
        entry_points=[],
    )

    class BrokenDistribution:
        def __init__(self):
            self.metadata = {
                "Author-email": "keep@example.com",
                "Description": "keep description",
            }

        @property
        def entry_points(self):
            raise RuntimeError("broken entry points")

    broken_distribution = BrokenDistribution()
    extract_code_blocks = Mock(return_value=[])
    filter_usage_lines = Mock()

    monkeypatch.setattr(
        "src.script_helper.main.distributions",
        lambda: [skipped_distribution, broken_distribution],
    )
    monkeypatch.setattr(
        "src.script_helper.main.utils.extract_code_blocks", extract_code_blocks
    )
    monkeypatch.setattr(
        "src.script_helper.main.utils.filter_usage_lines", filter_usage_lines
    )

    packages = collect_packages(["KEEP@example.com"])

    extract_code_blocks.assert_called_once_with("keep description")
    filter_usage_lines.assert_not_called()
    assert packages == {
        "unknown": {
            "Author-email": "keep@example.com",
            "Description": "keep description",
            "entry_points": [],
            "usage_examples": [],
        }
    }


def test_collect_packages_with_given_packages(monkeypatch):
    metadata = {
        "Name": "demo-package",
        "Author-email": "Author@Example.com",
        "Version": "2.0.0",
        "Description": "package description",
    }
    distribution = SimpleNamespace(
        metadata=metadata,
        entry_points=[
            SimpleNamespace(group="console_scripts", name="demo", value="demo:main")
        ],
    )
    metadata_1 = {
        "Name": "demo-package_1",
        "Author-email": "Author_1@Example.com",
        "Version": "2.0.0",
        "Description": "package_1 description",
    }
    distribution_1 = SimpleNamespace(
        metadata=metadata_1,
        entry_points=[
            SimpleNamespace(group="console_scripts", name="demo", value="demo:main")
        ],
    )
    extract_code_blocks = Mock(
        return_value=[
            {"language": "python", "code": "raw python"},
            {"language": "bash", "code": "raw bash"},
        ]
    )
    filter_usage_lines = Mock(side_effect=["filtered python", ""])

    monkeypatch.setattr(
        "src.script_helper.main.distributions", lambda: [distribution, distribution_1]
    )
    monkeypatch.setattr(
        "src.script_helper.main.utils.extract_code_blocks", extract_code_blocks
    )
    monkeypatch.setattr(
        "src.script_helper.main.utils.filter_usage_lines", filter_usage_lines
    )

    packages = collect_packages(package_names=["demo-package"])

    extract_code_blocks.assert_called_once_with("package description")
    assert filter_usage_lines.call_args_list == [
        (("raw python",), {}),
        (("raw bash",), {}),
    ]
    assert packages == {
        "demo-package": {
            "Name": "demo-package",
            "Author-email": "Author@Example.com",
            "Version": "2.0.0",
            "Description": "package description",
            "entry_points": ["console_scripts: demo = demo:main"],
            "usage_examples": [{"language": "python", "code": "filtered python"}],
        }
    }
