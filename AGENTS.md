# Work on this mod

Use JDK 21 and the checked-in Gradle wrapper. Keep the minimal mod runnable before and after initialisation.
Follow [Vigesco Gradle conventions](https://github.com/Vigesco/gradle-conventions/tree/main/docs/developers).
Keep identity and platform pins in `vigesco.toml`. Never edit the generated descriptor.

Keep the entry point safe on dedicated servers. Put client classes in `client` and load them only on the client.
Create packages as needed. Reserve `api` for supported interfaces and keep implementation details in `internal`.
Keep optional dependencies in `compat`. Require a gameplay mod only when the feature needs it.
Document breaking API changes and migrate saved data before changing persistent IDs or formats.

Run `./gradlew clean build`, `./gradlew runData`, and `./gradlew runGameTestServer`.
Verify the server reports at least one passing required test. Check client changes with `./gradlew runClient`
and server changes with `./gradlew runServer`. Keep the development server on loopback.
For template changes, run `python3 scripts/smoke.py` in the original template with Python 3.11 or later.

Update the player and developer guides with each feature. Describe gameplay, items, blocks, configuration,
and compatibility where relevant. Document integration points and link any published API reference.
Follow the [website guide](https://github.com/Vigesco/Website#publish-a-guide).
Check both guides with `node scripts/check-docs.mjs ../Website`.

Verify the version, licence, JAR contents, and Maven coordinates in `build/staging` before a release.
Follow the [central publication contract](https://github.com/Vigesco/maven/blob/main/docs/publication.md).
Never embed secrets, upload directly to storage, or publish without approval.
