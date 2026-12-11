from src.script_helper import utils


def test_extract_code_blocks_returns_empty_list_for_empty_description():
    assert utils.extract_code_blocks("") == []


def test_extract_code_blocks_returns_python_and_bash_blocks():
    description = """
Text before.

```python
print('hello')
```

```bash
script_helper --help
```

```text
ignored
```
"""

    assert utils.extract_code_blocks(description) == [
        {"language": "python", "code": "print('hello')"},
        {"language": "bash", "code": "script_helper --help"},
    ]


def test_filter_usage_lines_removes_install_commands_and_keeps_usage():
    code = """pip install script-helper
python -m pip install another-package
poetry add package
pytest
script_helper --help

python app.py
"""

    assert utils.filter_usage_lines(code) == "script_helper --help\n\npython app.py"


def test_build_package_panel_renders_entry_points_and_usage_examples():
    panel = utils.build_package_panel(
        "script-helper",
        {
            "Version": "1.2.3",
            "Summary": "Helpful package",
            "entry_points": ["console_scripts: script_helper = script_helper.cli:cli"],
            "usage_examples": [{"language": "python", "code": "print('example')"}],
        },
    )

    assert panel.title == "script-helper 1.2.3"
    assert "Summary: Helpful package" in panel.renderable.plain
    assert "EntryPoints:" in panel.renderable.plain
    assert (
        "console_scripts: script_helper = script_helper.cli:cli"
        in panel.renderable.plain
    )
    assert "Usage Examples:" in panel.renderable.plain
    assert "[python]" in panel.renderable.plain
    assert "print('example')" in panel.renderable.plain


def test_build_package_panel_handles_missing_entry_points_usage_examples():
    panel = utils.build_package_panel("script-helper", {"usage_examples": []})
    assert panel.title == "script-helper N/A"
    assert (
        panel.renderable.plain == "Summary: N/A\n\nEntryPoints: no entry points "
        "available.\n\nUsage Examples: no usage examples available.\n"
    )


def test_build_package_panel_ok():
    panel = utils.build_package_panel(
        name="script-helper",
        metadata={
            "entry_points": [
                "console_scripts: script_helper = script_helper.cli:cli",
                "gui_scripts: script_helper_gui = script_helper.gui:main",
            ],
            "usage_examples": [
                {"language": "python", "code": "print('Hello, World!')"},
                {"language": "bash", "code": "script_helper --help"},
            ],
        },
    )
    assert panel.title == "script-helper N/A"
    assert (
        panel.renderable.plain == "Summary: N/A\n\nEntryPoints:\n  "
        "- console_scripts: script_helper = script_helper.cli:cli\n  "
        "- gui_scripts: script_helper_gui = script_helper.gui:main\n\nUsage Examples:"
        "\n\n[python]\nprint('Hello, World!')\n\n[bash]\nscript_helper --help\n"
    )
