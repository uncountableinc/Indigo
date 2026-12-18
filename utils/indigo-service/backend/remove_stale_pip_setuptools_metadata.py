import argparse
import json
from pathlib import Path


VENDOR_PATH = Path("usr/local/lib/python3.11/site-packages/pip/_vendor/vendor.txt")
BOM_PATH = Path("usr/local/lib/python3.11/site-packages/pip/_vendor/bom.cdx.json")
STALE_VENDOR_LINE = "setuptools==70.3.0"
STALE_BOM_REF = "pkg:pypi/setuptools@70.3.0"


def remove_stale_metadata(root: Path) -> None:
    vendor_path = root / VENDOR_PATH
    vendor_path.write_text(
        "".join(
            line
            for line in vendor_path.read_text().splitlines(keepends=True)
            if line.strip() != STALE_VENDOR_LINE
        )
    )

    bom_path = root / BOM_PATH
    bom = json.loads(bom_path.read_text())
    bom["components"] = [
        component
        for component in bom["components"]
        if component.get("bom-ref") != STALE_BOM_REF
    ]
    dependencies = []
    for dependency in bom["dependencies"]:
        if dependency.get("ref") == STALE_BOM_REF:
            continue
        if "dependsOn" in dependency:
            dependency = {
                **dependency,
                "dependsOn": [
                    reference
                    for reference in dependency["dependsOn"]
                    if reference != STALE_BOM_REF
                ],
            }
        dependencies.append(dependency)
    bom["dependencies"] = dependencies
    bom_path.write_text(json.dumps(bom, indent=2) + "\n")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=Path("/"))
    args = parser.parse_args()
    remove_stale_metadata(args.root)


if __name__ == "__main__":
    main()
