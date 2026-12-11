"""The workspace version is authoritative; update Cargo's derived dependency/lock versions."""

import os
from pathlib import Path
import re
import subprocess
import sys
import tomllib

ROOT = Path(__file__).resolve().parent.parent


def parts(version):
    if not re.fullmatch(r"(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)", version):
        raise ValueError(f"expected a stable X.Y.Z version, got {version!r}")
    return tuple(map(int, version.split(".")))


def next_version(old, change):
    major, minor, patch = parts(old)
    if change == "major":
        new = f"{major + 1}.0.0"
    elif change == "minor":
        new = f"{major}.{minor + 1}.0"
    elif change == "patch":
        new = f"{major}.{minor}.{patch + 1}"
    else:
        new = change
    if parts(new) <= parts(old):
        raise ValueError(f"new version {new} must be greater than {old}")
    return new


def check():
    workspace = tomllib.loads((ROOT / "Cargo.toml").read_text(encoding="utf-8"))["workspace"]
    version = workspace["package"]["version"]
    parts(version)
    names = set()
    for member in workspace["members"]:
        package = tomllib.loads((ROOT / member / "Cargo.toml").read_text(encoding="utf-8"))["package"]
        if package["version"] != {"workspace": True}:
            raise ValueError(f"{member} must inherit version.workspace")
        names.add(package["name"])
    for name, dependency in workspace["dependencies"].items():
        if isinstance(dependency, dict) and "path" in dependency and dependency.get("version") != version:
            raise ValueError(f"{name}'s derived dependency version must be {version}; use cargo xtask bump")
    packages = tomllib.loads((ROOT / "Cargo.lock").read_text(encoding="utf-8"))["package"]
    locked = {p["name"]: p["version"] for p in packages if p["name"] in names and "source" not in p}
    if locked != dict.fromkeys(names, version):
        raise ValueError("Cargo.lock disagrees with the workspace version; use cargo xtask bump")
    return version


def bump(change):
    old = check()
    new = next_version(old, change)
    manifest = ROOT / "Cargo.toml"
    lock = ROOT / "Cargo.lock"
    before, old_lock = manifest.read_bytes(), lock.read_bytes()
    section = ""
    lines = []
    for line in before.decode("utf-8").splitlines(keepends=True):
        if line.startswith("["):
            section = line.strip()
        if section == "[workspace.package]" or (section == "[workspace.dependencies]" and "path =" in line):
            line = line.replace(f'version = "{old}"', f'version = "{new}"')
        lines.append(line)
    try:
        manifest.write_bytes("".join(lines).encode("utf-8"))
        subprocess.run([os.environ.get("CARGO", "cargo"), "update", "--workspace", "--offline"], cwd=ROOT, check=True)
        if check() != new:
            raise ValueError("version update did not apply; manifest formatting needs attention")
    except BaseException:
        manifest.write_bytes(before)
        lock.write_bytes(old_lock)
        raise
    print(f"{old} -> {new}")


if __name__ == "__main__":
    try:
        if sys.argv[1:] == ["--check"]:
            print(check())
        elif len(sys.argv) == 2:
            bump(sys.argv[1])
        else:
            raise ValueError("usage: version.py --check|patch|minor|major|X.Y.Z")
    except (ValueError, subprocess.CalledProcessError) as error:
        sys.exit(str(error))
