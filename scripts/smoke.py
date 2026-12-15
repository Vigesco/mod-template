"""Exercise the initializer and both local Maven version types in a disposable copy."""

import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import tomllib
from xml.etree import ElementTree
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
POSTAL = ["--name", "Vigesco: Postal", "--id", "vigesco_postal", "--package", "gg.vigesco.postal"]


def snapshot(project):
    """Capture bytes and modes to catch partial writes on rejected input."""
    return {file.relative_to(project): (file.read_bytes(), file.stat().st_mode)
            for file in project.rglob("*") if file.is_file()}


def initialise(project, arguments, *, reject=False):
    before = snapshot(project)
    result = subprocess.run([sys.executable, "scripts/initialise.py", *arguments], cwd=project,
                            capture_output=True, text=True)
    if reject:
        assert result.returncode == 2, result
    else:
        assert result.returncode == 0, result.stderr
    if reject or "--dry-run" in arguments:
        assert snapshot(project) == before


def check_initializer(project):
    for directory in ["src/main", "src/test", "config", "docs", "gradle", "scripts"]:
        shutil.copytree(ROOT / directory, project / directory)
    for filename in ["gradlew", "gradlew.bat", "README.md", "vigesco.toml", "gradle.properties",
                     "build.gradle.kts", "settings.gradle.kts"]:
        shutil.copy2(ROOT / filename, project)
    (project / "unrelated.txt").write_bytes(b"vigesco_template\r\n")
    original = snapshot(project)
    initialise(project, [*POSTAL, "--dry-run"])
    initialise(project, [*POSTAL, "--package", "gg.class.postal"], reject=True)
    initialise(project, [*POSTAL, "--id", "../bad"], reject=True)
    initialise(project, [*POSTAL, "--name", "Bad\nname"], reject=True)

    collision = project / "src/main/resources/data/vigesco_postal/structure/empty.nbt"
    collision.parent.mkdir(parents=True)
    collision.write_bytes(b"existing")
    initialise(project, POSTAL, reject=True)
    collision.unlink()

    initialise(project, POSTAL)
    initialise(project, POSTAL, reject=True)
    after = snapshot(project)
    for path in original:
        if path.parts[0] in {"gradle", "gradlew", "gradlew.bat", "unrelated.txt"}:
            assert original[path] == after[path], path
    assert collision.read_bytes() == original[Path("src/main/resources/data/vigesco_template/structure/empty.nbt")][0]
    for path, (contents, _) in after.items():
        if path.parts[0] in {"src", "docs", "README.md", "settings.gradle.kts", "vigesco.toml"}:
            assert not re.search(rb"vigesco[_-]template|TemplateMod|gg.vigesco.template|Vigesco: Template", contents), path


def check_staging(project, version):
    folder = project / "build/staging/gg/vigesco/vigesco-postal" / version
    pom, = folder.glob("*.pom")
    metadata = ElementTree.parse(pom)
    assert metadata.findtext("{*}groupId") == "gg.vigesco"
    assert metadata.findtext("{*}artifactId") == "vigesco-postal"
    assert metadata.findtext("{*}version") == version
    assert not metadata.findall(".//{*}dependency")
    for suffix in ["-sources.jar", "-javadoc.jar"]:
        assert pom.with_name(pom.stem + suffix).is_file()
    with ZipFile(pom.with_suffix(".jar")) as jar:
        assert "gg/vigesco/postal/PostalMod.class" in jar.namelist()
        assert "data/vigesco_postal/structure/empty.nbt" in jar.namelist()
        lang = json.loads(jar.read("assets/vigesco_postal/lang/en_us.json"))
        assert lang["mod.vigesco_postal.name"] == "Vigesco: Postal"
        loader = tomllib.loads(jar.read("META-INF/neoforge.mods.toml").decode())
        mod, = loader["mods"]
        assert (mod["modId"], mod["displayName"], mod["version"]) == ("vigesco_postal", "Vigesco: Postal", version)
        deps = loader["dependencies"]["vigesco_postal"]
        assert {dep["modId"] for dep in deps} == {"minecraft", "neoforge"}


def main():
    """Run the same Gradle wrapper and loader that a new mod uses."""
    with tempfile.TemporaryDirectory() as directory:
        project = Path(directory)
        check_initializer(project)
        wrapper = project / ("gradlew.bat" if os.name == "nt" else "gradlew")
        staging = "publishAllPublicationsToStagingRepository"
        subprocess.run([wrapper, "clean", "runData", "build", staging, "runGameTestServer"],
                       cwd=project, check=True)
        log = (project / "runs/gameTestServer/logs/latest.log").read_text(encoding="utf-8")
        assert re.search(r"All [1-9]\d* required tests passed", log)
        check_staging(project, "0.1.0-SNAPSHOT")

        metadata = project / "vigesco.toml"
        text = metadata.read_text(encoding="utf-8")
        metadata.write_text(text.replace("0.1.0-SNAPSHOT", "0.1.0"), encoding="utf-8")
        subprocess.run([wrapper, "clean", "build", staging], cwd=project, check=True)
        check_staging(project, "0.1.0")
        print("Postal initialisation, GameTests, snapshot and release staging passed.")


if __name__ == "__main__":
    main()
