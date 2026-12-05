package com.ashbis.navidadmod;

/** Datos de una decoracion (generados desde tools/gen_assets.py). */
public record DecoSpec(String name, boolean wall, int light, boolean tint,
                       double x1, double y1, double z1, double x2, double y2, double z2) {
}
