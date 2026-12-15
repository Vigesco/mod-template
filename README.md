# Create a Vigesco mod

Use **Use this template** on GitHub and clone the new repository. Install Python 3.11 or later
and set `JAVA_HOME` to a JDK 21 installation. Run this command in the fresh copy before editing it.

```sh
python3 scripts/initialise.py --name "Vigesco: Postal" --id vigesco_postal --package gg.vigesco.postal
```

Use `--dry-run` to preview paths. Use lowercase Java package names and a lowercase mod ID
of 2 to 64 letters, digits, or underscores, starting with a letter. The final package component
sets the entry point name. The script converts underscores in the ID to hyphens for Maven.
It removes these setup instructions and refuses a second run. You can build the original template unchanged.

# Vigesco: Template

Build this NeoForge mod for Minecraft 1.21.1 with JDK 21. On Windows, use `gradlew.bat` in place of `./gradlew`.
The first build downloads and compiles Minecraft.

```sh
./gradlew clean build
./gradlew runGameTestServer
./gradlew runClient
./gradlew runServer
```

The build runs Checkstyle and JUnit. Find the playable JAR in `build/libs` alongside the sources and Javadoc JARs.
Check the GameTest summary for at least one required test. Run the client and dedicated server
in separate terminals. Keep `server-ip=127.0.0.1` in `runs/server/server.properties`.
The development server disables authentication and preserves existing settings.

## Change the mod

Edit `vigesco.toml` for the description, version, licence, and platform versions.
Keep `mod.id` equal to `TemplateMod.ID`. The [Gradle conventions](https://github.com/Vigesco/gradle-conventions)
generate the loader descriptor. Add data providers before running `./gradlew runData`.
Commit generated files under `src/generated/resources` and exclude the cache.

Use the filtered [Vigesco release repository](https://maven.vigesco.gg/) for published dependencies.
For optional integrations, add a pinned `compileOnly` dependency and use `additionalRuntimeClasspath` for local testing.
Keep references to optional classes behind a mod presence check.

## Check the guides

Edit the [player guide](docs/players/index.md) and [developer guide](docs/developers/index.md).
Use one plain H1, relative Markdown links with extensions, and absolute HTTPS image URLs.
Run `node scripts/check-docs.mjs ../Website` with the [Website dependencies](https://github.com/Vigesco/Website#publish-a-guide) installed.

Before publication, register both directories in Website's `packages/content/sources.json` at the same
`mod/<slug>` mount. Update each site's mod index. Use `main` for development and a matching tag for stable guides.
Rebuild [Vigesco](https://vigesco.gg/) and [developer documentation](https://dev.vigesco.gg/) after changes.

## Stage a build locally

Run `./gradlew clean build publishAllPublicationsToStagingRepository`.
Inspect `build/staging/gg/vigesco/vigesco-template/`. For a local release rehearsal,
change the version in `vigesco.toml` to a stable version before staging. Restore the development version afterwards.

The licence field uses the conventions example's temporary "All Rights Reserved" value.
Choose a licence and add the licence file before distribution.
The [central publisher](https://github.com/Vigesco/maven/blob/main/docs/publication.md)
currently accepts only Gradle conventions releases. Mod releases require upstream registration
and an approved release workflow. Snapshots stay local. This repository has no upload credentials or distribution jobs.

Follow the [contributor instructions](AGENTS.md) and [organisation PR title rules](https://github.com/Vigesco/.github/blob/main/.github/workflows/pr-title.yml).
