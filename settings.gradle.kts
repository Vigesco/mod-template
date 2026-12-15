pluginManagement {
	repositories {
		maven("https://maven.vigesco.gg/releases") {
			content { includeGroupByRegex("gg[.]vigesco([.].*)?") }
		}
		mavenCentral()
		gradlePluginPortal()
	}
}

rootProject.name = "vigesco-template"
