"""Generate and verify the repository's source dependency inventory."""

import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parents[2]
BOM = ROOT / "sbom.cdx.json"
PROPERTY = "park:sbom:manifest-sha256"
MANIFESTS = {"requirements.txt", "pyproject.toml", "poetry.lock", "Pipfile.lock", "uv.lock",
             "package.json", "package-lock.json", "npm-shrinkwrap.json", "yarn.lock",
             "pnpm-lock.yaml", "go.mod", "go.sum", "Cargo.toml", "Cargo.lock",
             "Gemfile.lock", "composer.lock", "pom.xml", "build.gradle", "build.gradle.kts",
             "packages.lock.json", "mix.lock"}


def manifest_hashes(root):
    """Hash tracked dependency manifests so edits cannot leave the snapshot stale."""
    names = subprocess.check_output(["git", "ls-files", "-z"], cwd=root).decode().split("\0")
    result = {}
    for name in names:
        path = Path(name)
        if path.name in MANIFESTS or re.fullmatch(r"requirements[^/]*\.txt", path.name) or path.suffix in (".csproj", ".fsproj"):
            result[name] = hashlib.sha256((root / path).read_bytes()).hexdigest()
    return result


def enrich(root, data):
    """Record manifest hashes and declared unpinned requirements omitted by Trivy."""
    metadata = data.setdefault("metadata", {})
    metadata["properties"] = [p for p in metadata.get("properties", []) if p.get("name") != PROPERTY]
    metadata["properties"].append({"name": PROPERTY, "value": json.dumps(manifest_hashes(root), sort_keys=True, separators=(",", ":"))})
    components = data.setdefault("components", [])
    refs = {c.get("purl", "").split("@", 1)[0] for c in components}
    for name in manifest_hashes(root):
        if not re.fullmatch(r"requirements[^/]*\.txt", Path(name).name):
            continue
        for line in (root / name).read_text(encoding="utf-8").splitlines():
            match = re.match(r"^([A-Za-z0-9][A-Za-z0-9_.-]*)(?:\[[^]]+\])?\s*([<>!~]=[^;#\s]+)", line.strip())
            if not match:
                continue
            package = re.sub(r"[-_.]+", "-", match.group(1)).lower()
            purl = "pkg:pypi/" + package
            if purl not in refs:
                components.append({"type": "library", "name": package, "purl": purl,
                                   "properties": [{"name": "park:declared-requirement", "value": line.strip()},
                                                  {"name": "park:manifest", "value": name}]})
                refs.add(purl)
    return data


def verify(root, path):
    """Reject missing or stale committed CycloneDX inventory."""
    data = json.loads(path.read_text(encoding="utf-8"))
    if data.get("bomFormat") != "CycloneDX" or not data.get("specVersion") or not isinstance(data.get("components"), list):
        raise ValueError("invalid CycloneDX inventory")
    properties = [p.get("value") for p in data.get("metadata", {}).get("properties", []) if p.get("name") == PROPERTY]
    if len(properties) != 1 or json.loads(properties[0]) != manifest_hashes(root):
        raise ValueError("SBOM is stale: regenerate sbom.cdx.json after dependency manifest changes")


def main():
    """Generate or check the committed SBOM."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("generate", "check"))
    args = parser.parse_args()
    if args.command == "generate":
        output = subprocess.check_output(["trivy", "fs", "--config", "", "--skip-dirs", ".git",
                                          "--skip-files", "sbom.cdx.json", "--format", "cyclonedx", "."], cwd=ROOT)
        data = enrich(ROOT, json.loads(output))
        BOM.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    verify(ROOT, BOM)
    print("SBOM matches tracked dependency manifests.")


if __name__ == "__main__":
    main()
