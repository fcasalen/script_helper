## script_helper
![coverage](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fraw.githubusercontent.com%2Ffcasalen%2Fscript_helper%2Frefs%2Fheads%2Fmain%2Fcoverage_state.json&query=%24.totals.percent_covered_display&suffix=%25&label=coverage
)
![versions](https://img.shields.io/badge/python-3.11+-blue)
[![license](https://img.shields.io/badge/license-MIT-green)](./LICENSE)

A simple package to get packages metadata based on author email

## Installation
```bash
pip install git+https://github.com/fcasalen/script_helper.git
```


## Usage Examples
Python API
```python
# basic usage
from script_helper import collect_packages

# Find packages by a single author email
packages = collect_packages(["example@domain.com"])

# Print the package names found
print(f"Found {len(packages)} packages:")
for package_name, package_metadata in packages.items():
    print(f"{package_name}: {package_metadata}")

# Find packages by package names
packages = collect_packages(package_names=["package1", "package2"])
print(f"Found {len(packages)} packages:")
for package_name, package_metadata in packages.items():
    print(f"{package_name}: {package_metadata}")
```

Command Line Interface (CLI)
```bash

# Find all packages
script_helper

# Find packages by a single author email
script_helper --emails your.email@example.com

# Find packages by a single package
script_helper --package-names your_package_name

# Find packages by multiple author emails and saving json
script_helper --emails dev1@company.com dev2@company.com another@email.org --save-json
```
## Notes

## Development
Feel free to contribute! Fork the repository, make your changes, and submit a pull request.

Run the following commands to set up pre-commit hooks for code quality and security checks and to check for any secrets in the codebase before committing.

```bash
pre-commit install
detect-secrets scan > .secrets.baseline
```
