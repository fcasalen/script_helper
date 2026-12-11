import argparse
import json

from rich.console import Console

from .main import collect_packages
from .utils import build_package_panel


def cli():
    """
    Command-line interface for the script.
    """
    parser = argparse.ArgumentParser(
        description="Collect Python packages metadata by author email and print name,"
        " version, entry_points and examples in the console."
    )
    parser.add_argument(
        "--emails",
        nargs="+",
        default=[],
        help="List of author emails to search for. If not provided, all packages will"
        " be returned.",
    )
    parser.add_argument(
        "--package-names",
        nargs="+",
        default=[],
        help="List of package names to filter. If not provided, all packages will be"
        " returned.",
    )
    parser.add_argument(
        "--save-json",
        action="store_true",
        help="Export the results to JSON in the current directory. The json will have"
        " the whole metadata for each distribution.",
    )
    args = parser.parse_args()
    packages = collect_packages(
        emails=args.emails,
        package_names=args.package_names,
    )
    console = Console()
    if not packages:
        console.print("No packages found matching the criteria.")
        return
    if args.save_json:
        with open("packages.json", "w", encoding="utf-8") as f:
            json.dump(packages, f, indent=4)
        console.print("Results saved to packages.json")
    message = f"Found {len(packages)} packages"
    if args.emails:
        message += f" authored by emails: {', '.join(args.emails)}"
    if args.package_names:
        message += f" with names: {', '.join(args.package_names)}"
    console.print(message)
    for name, metadata in packages.items():
        panel = build_package_panel(name, metadata)
        console.print(panel)
        console.print()


if __name__ == "__main__":
    SystemExit(cli())
