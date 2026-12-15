# Integrate with Vigesco: Template

This development build exposes no supported Java API. Keep optional integrations
in `compat` and load them only when the other mod is present.

To test against a local build, run `./gradlew clean publishAllPublicationsToStagingRepository`.
In the consuming project, add the absolute path to `build/staging` as a Maven repository.
Use the coordinate `gg.vigesco:vigesco-template:0.1.0-SNAPSHOT` for this initial build.
Check `vigesco.toml` for the current version.
