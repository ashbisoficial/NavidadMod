package com.ashbis.navidadmod;

import net.minecraftforge.common.ForgeConfigSpec;

/** Opciones del servidor: config/navidadmod-common.toml (fuera del mundo, no toca datos guardados). */
public final class ServerConfig {
    public static final ForgeConfigSpec SPEC;
    public static final ForgeConfigSpec.BooleanValue SNOW_ENABLED;

    static {
        ForgeConfigSpec.Builder b = new ForgeConfigSpec.Builder();
        SNOW_ENABLED = b.comment("Nieve cayendo para todos los jugadores (se cambia con /navidad nieve on|off).")
                .define("snowEnabled", true);
        SPEC = b.build();
    }

    private ServerConfig() {
    }
}
