import re

from rich.panel import Panel
from rich.text import Text


def extract_code_blocks(description: str) -> list[dict]:
    """Returns a list of code blocks extracted from the description. Each block is a
    dictionary with 'language' and 'code' keys.

    Args:
        description (str): The description text to extract code blocks from.

    Returns:
        list[dict]: A list of dictionaries, each containing 'language' and 'code' keys.
    """
    if not description:
        return []

    pattern = re.compile(
        r"```(python|bash)\s*\n(.*?)```",
        re.DOTALL | re.IGNORECASE,
    )

    blocks = []
    for match in pattern.finditer(description):
        lang = match.group(1).lower()
        code = match.group(2).strip("\n")
        blocks.append({"language": lang, "code": code})
    return blocks


def filter_usage_lines(code: str) -> str:
    """Filters out lines from the code block that are likely to be installation
    commands or irrelevant to usage examples.

    Args:
        code (str): The code block to filter.

    Returns:
        str: The filtered code block with installation lines removed.
    """
    lines = code.splitlines()
    filtered = []
    for line in lines:
        stripped = line.strip()
        if not stripped:
            filtered.append(line)
            continue
        lowered = stripped.lower().split(" ")[0]
        if lowered in [
            "pip",
            "pip3",
            "poetry",
            "git",
            "conda",
            "pre-commit",
            "detect-secrets",
            "pytest",
        ]:
            continue
        if stripped.startswith("python -m pip"):
            continue
        filtered.append(line)
    filtered_code = "\n".join(filtered).strip()
    return filtered_code


def build_package_panel(name: str, metadata: dict) -> Panel:
    """Builds a Rich Panel displaying package information.

    Args:
        name (str): The name of the package.
        metadata (dict): The metadata of the package.

    Returns:
        Panel: A Rich Panel object containing the package information.
    """
    version = metadata.get("Version", "N/A")
    title = f"{name} {version}"
    summary = metadata.get("Summary", "N/A")
    summary_line = f"Summary: {summary}"
    entry_points = metadata.get("entry_points", [])
    if entry_points:
        ep_header = "EntryPoints:"
        ep_lines = "\n".join(f"  - {ep}" for ep in entry_points)
        entry_points_block = f"{ep_header}\n{ep_lines}"
    else:
        entry_points_block = "EntryPoints: no entry points available."
    body_text = Text()
    body_text.append(summary_line + "\n\n", style="green")
    body_text.append(entry_points_block, style="yellow")
    body_text.append("\n\nUsage Examples:", style="cyan")
    usage_examples = metadata.get("usage_examples", [])
    if not usage_examples:
        body_text.append(" no usage examples available.\n", style="red")
    else:
        body_text.append("\n")
        for example in usage_examples:
            body_text.append(
                f"\n[{example['language']}]\n{example['code']}\n", style="magenta"
            )
    panel = Panel(
        body_text,
        title=title,
        border_style="blue",
        expand=False,
    )
    return panel
