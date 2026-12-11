from importlib.metadata import distributions

from . import utils


def collect_packages(
    emails: list[str] = None, package_names: list[str] = None
) -> dict[str, dict[str, str]]:
    """
    Collects metadata of all packages authored by the specified email address and
    filters by package names if provided.

    Args:
        emails (list[str], optional): The author emails list to search for. If nothing
            is passed, the function returns all packages. Default is None.
        package_names (list[str], optional): The package names list to filter. If
            nothing is passed, the function returns all packages. Default is None.

    Raises:
        AssertionError: If any of the provided emails are not strings or do not
            contain an "@" symbol, or if any of the provided package names are not
            strings.

    Returns:
        dict: Dictionary mapping package names to their metadata
    """
    if emails is not None:
        assert all(isinstance(email, str) for email in emails), (
            "All target emails must be strings"
        )
        assert all("@" in email for email in emails), (
            "All target emails must be valid email addresses"
        )
    if package_names is not None:
        assert all(isinstance(name, str) for name in package_names), (
            "All target package names must be strings"
        )
    emails_lower = [e.lower() for e in emails] if emails else []
    return _assess_distributions(emails_lower=emails_lower, package_names=package_names)


def _assess_distributions(
    emails_lower: list[str] = None, package_names: list[str] = None
) -> dict[str, dict]:
    """
    Assess distributions based on provided emails and package names.

    Args:
        emails_lower (list[str], optional): List of lowercase emails to filter packages.
            Defaults to None.
        package_names (list[str], optional): List of package names to filter packages.
            Defaults to None.

    Returns:
        dict[str, dict]: Dictionary mapping package names to their metadata
    """
    packages: dict[str, dict] = {}
    for dist in distributions():
        meta = dist.metadata
        name = meta.get("Name", dist.metadata.get("Name", "unknown"))
        author_email = (meta.get("Author-email") or "").lower()

        if emails_lower:
            if not any(e in author_email for e in emails_lower):
                continue

        if package_names:
            if name not in package_names:
                continue

        entry_points = []
        try:
            for ep in dist.entry_points:
                entry_points.append(f"{ep.group}: {ep.name} = {ep.value}")
        except Exception:
            pass
        meta["entry_points"] = entry_points
        description = meta.get("Description", "")
        code_blocks = utils.extract_code_blocks(description)
        usage_examples = []
        for block in code_blocks:
            filtered_code = utils.filter_usage_lines(block["code"])
            if filtered_code:
                usage_examples.append(
                    {
                        "language": block["language"],
                        "code": filtered_code,
                    }
                )
        meta["usage_examples"] = usage_examples
        packages[name] = dict(meta)
    return packages
