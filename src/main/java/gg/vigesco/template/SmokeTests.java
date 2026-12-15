package gg.vigesco.template;

import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.neoforged.fml.ModList;
import net.neoforged.neoforge.gametest.GameTestHolder;
import net.neoforged.neoforge.gametest.PrefixGameTestTemplate;

/** Checks the actual server load, including the generated loader descriptor. */
@GameTestHolder(TemplateMod.ID)
@PrefixGameTestTemplate(false)
public final class SmokeTests {
	/** Minecraft creates a test holder when it invokes a GameTest. */
	public SmokeTests() {
	}

	/**
	 * Checks that NeoForge loaded the expected mod ID.
	 *
	 * @param helper current server test context
	 */
	@GameTest(template = "empty")
	public static void modLoads(GameTestHelper helper) {
		helper.assertTrue(ModList.get().isLoaded(TemplateMod.ID), "Mod missing from the server");
		helper.succeed();
	}
}
