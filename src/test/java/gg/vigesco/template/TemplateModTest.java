package gg.vigesco.template;

import static org.junit.jupiter.api.Assertions.assertNotNull;

import org.junit.jupiter.api.Test;

class TemplateModTest {
	@Test
	void englishTranslationsUseTheModNamespace() {
		String path = "/assets/" + TemplateMod.ID + "/lang/en_us.json";
		assertNotNull(getClass().getResource(path), path);
	}
}
