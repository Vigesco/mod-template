"""Rename a fresh copy of the mod template without touching Git history."""

import argparse
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import tomllib

ROOT = Path(__file__).resolve().parents[1]
JAVA_KEYWORDS = set("""
abstract assert boolean break byte case catch char class const continue default do
double else enum extends final finally float for goto if implements import instanceof
int interface long native new package private protected public return short static
strictfp super switch synchronized this throw throws transient try void volatile while
true false null
""".split())
DEVICE = re.compile(r"con|prn|aux|nul|com[1-9]|lpt[1-9]")


def validate(args):
    """Use portable path components and plain text shared by TOML, JSON and Markdown."""
    if not re.fullmatch(r"[\w][\w .:,'&+()-]{0,79}", args.name) or args.name != args.name.strip():
        raise ValueError("Use a plain display name of 1 to 80 characters.")
    if not re.fullmatch(r"[a-z][a-z0-9_]{1,63}", args.id) or DEVICE.fullmatch(args.id):
        raise ValueError("Use a 2 to 64 character lowercase mod ID starting with a letter.")
    if args.id in {"minecraft", "neoforge", "java", "forge", "vigesco_template"}:
        raise ValueError("Choose a new, non-reserved mod ID.")
    for part in args.package.split("."):
        if not re.fullmatch("[a-z][a-z0-9_]*", part) or part in JAVA_KEYWORDS or DEVICE.fullmatch(part):
            raise ValueError(f"Invalid lowercase Java package component: {part!r}")
    if args.package.split(".")[0] == "java":
        raise ValueError("The JVM reserves java.* packages.")
    if not args.dry_run and (ROOT / ".git").exists():
        origin = subprocess.run(["git", "remote", "get-url", "origin"], cwd=ROOT,
                                capture_output=True, text=True).stdout.strip()
        if re.search(r"[:/]vigesco/mod-template(?:\.git)?/?$", origin, re.I):
            raise ValueError("Create a copy first. This checkout points at Vigesco/mod-template.")


def plan(args):
    """Prepare only the known template files. Check every path before writing."""
    artifact = args.id.replace("_", "-")
    entry = "".join(word.capitalize() for word in args.package.split(".")[-1].split("_")) + "Mod"
    replacements = {
        "gg.vigesco.template": args.package,
        "gg/vigesco/template": args.package.replace(".", "/"),
        "TemplateMod": entry,
        "vigesco_template": args.id,
        "vigesco-template": artifact,
        "Vigesco: Template": args.name,
    }
    if any(old in new for old in replacements for new in replacements.values()):
        raise ValueError("Choose an identity without the template placeholders.")

    paths = [
        "vigesco.toml", "settings.gradle.kts", "README.md",
        "src/main/java/gg/vigesco/template/TemplateMod.java",
        "src/main/java/gg/vigesco/template/SmokeTests.java",
        "src/test/java/gg/vigesco/template/TemplateModTest.java",
        "src/main/resources/assets/vigesco_template/lang/en_us.json",
        "src/main/resources/data/vigesco_template/structure/empty.nbt",
        "docs/players/index.md", "docs/players/getting-started.md",
        "docs/developers/index.md", "docs/developers/api.md",
    ]
    if (ROOT / ".git").exists():
        status = subprocess.run(["git", "status", "--porcelain", "--", *paths],
                                cwd=ROOT, capture_output=True, text=True)
        if status.returncode or status.stdout:
            raise ValueError("Use a fresh checkout. Template files have local changes or Git status failed.")

    changes = []
    for path in paths:
        source = ROOT / path
        destination = path
        for old, new in replacements.items():
            destination = destination.replace(old, new)
        target = ROOT / destination
        for file in (source, target):
            for part in [file, *file.parents]:
                if part == ROOT:
                    break
                if part.is_symlink() or (part != file and part.exists() and not part.is_dir()):
                    raise ValueError(f"Unsafe path: {part}")
        if source != target and target.exists():
            raise ValueError(f"Destination exists: {target}")

        data = source.read_bytes()
        if source.suffix != ".nbt":
            text = data.decode()
            if path == "vigesco.toml":
                mod = tomllib.loads(text)["mod"]
                if mod["id"] != "vigesco_template" or mod["name"] != "Vigesco: Template":
                    raise ValueError("Already initialised or modified vigesco.toml.")
            if path == "README.md":
                if not text.startswith("# Create a Vigesco mod"):
                    raise ValueError("Expected the original README setup instructions.")
                text = text[text.index("# Vigesco: Template"):]
            if not any(token in text for token in replacements):
                raise ValueError(f"Missing template identity in {path}")
            for old, new in replacements.items():
                text = text.replace(old, new)
            if any(token in text for token in replacements):
                raise ValueError(f"Unresolved template identity in {path}")
            data = text.encode()
        changes.append((source, target, data))
    return changes


def apply(changes):
    """Stage bytes on the same filesystem and restore originals on write failure."""
    with tempfile.TemporaryDirectory(dir=ROOT) as directory:
        staging = Path(directory)
        for index, (source, target, data) in enumerate(changes):
            staged = staging / str(index)
            staged.write_bytes(data)
            shutil.copymode(source, staged)

        backups = []
        try:
            for index, (source, target, _) in enumerate(changes):
                target.parent.mkdir(parents=True, exist_ok=True)
                backup = staging / f"{index}.original"
                source.rename(backup)
                backups.append((backup, source, target))
                (staging / str(index)).replace(target)
        except OSError:
            for backup, source, target in reversed(backups):
                target.unlink(missing_ok=True)
                backup.replace(source)
            raise


def main():
    """Validate the requested identity and optionally preview the file changes."""
    parser = argparse.ArgumentParser(description=__doc__)
    for option in ("name", "id", "package"):
        parser.add_argument("--" + option, required=True)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    try:
        validate(args)
        changes = plan(args)
        if args.dry_run:
            for source, target, _ in changes:
                print(source.relative_to(ROOT), "->", target.relative_to(ROOT))
            return
        apply(changes)
    except (ValueError, OSError, KeyError) as error:
        parser.error(str(error))

    wrapper = "gradlew.bat" if os.name == "nt" else "./gradlew"
    for tasks in ["clean build", "runGameTestServer", "runClient", "runServer"]:
        print(wrapper, tasks)


if __name__ == "__main__":
    main()
