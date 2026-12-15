plugins {
	id("gg.vigesco.neoforge") version "0.1.0"
	`maven-publish`
	checkstyle
}

repositories {
	mavenCentral()
}

java {
	withSourcesJar()
	withJavadocJar()
}

dependencies {
	testImplementation(platform("org.junit:junit-bom:5.12.2"))
	testImplementation("org.junit.jupiter:junit-jupiter")
	testRuntimeOnly("org.junit.platform:junit-platform-launcher")
}

tasks.test {
	useJUnitPlatform()
}

val modId = neoForge.mods.single().name
val generatedResources = file("src/generated/resources")
sourceSets.main {
	resources.srcDir(generatedResources)
	resources.exclude(".cache/**")
}

neoForge.runs {
	// GameTests write their own server.properties and world.
	configureEach {
		gameDirectory.set(layout.projectDirectory.dir("runs/$name"))
	}

	create("data") {
		data()
		programArguments.addAll(
			"--mod", modId,
			"--all",
			"--output", generatedResources.absolutePath,
			"--existing", file("src/main/resources").absolutePath,
		)
	}
	create("gameTestServer") {
		type = "gameTestServer"
		systemProperty("neoforge.enabledGameTestNamespaces", modId)
	}
}

publishing {
	publications {
		create<MavenPublication>("mod") {
			from(components["java"])
		}
	}
	repositories {
		maven {
			name = "staging"
			url = uri(layout.buildDirectory.dir("staging"))
		}
	}
}

checkstyle {
	toolVersion = "10.26.1"
}
