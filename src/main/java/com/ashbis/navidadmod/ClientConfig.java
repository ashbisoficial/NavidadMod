package com.ashbis.navidadmod;

import net.minecraftforge.common.ForgeConfigSpec;

/** Opciones de ambientacion (solo cliente): config/navidadmod-client.toml */
public final class ClientConfig {
    public static final ForgeConfigSpec SPEC;
    public static final ForgeConfigSpec.BooleanValue CHRISTMAS_MODE;
    public static final ForgeConfigSpec.IntValue SNOW_DENSITY;
    public static final ForgeConfigSpec.BooleanValue SOFT_FOG;

    static {
        ForgeConfigSpec.Builder b = new ForgeConfigSpec.Builder();
        CHRISTMAS_MODE = b.comment("Ambiente navideño: nieve cayendo y atmosfera suave (no cambia el mundo).")
                .define("christmasMode", true);
        SNOW_DENSITY = b.comment("Cantidad de copos de nieve (0 = ninguno, 20 = ventisca).")
                .defineInRange("snowDensity", 6, 0, 20);
        SOFT_FOG = b.comment("Tinte azul/blanco suave en la niebla y el horizonte.")
                .define("softFog", true);
        SPEC = b.build();
    }

    private ClientConfig() {
    }
}
