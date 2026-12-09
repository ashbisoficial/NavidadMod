package com.ashbis.navidadmod.client;

import com.ashbis.navidadmod.ClientConfig;
import com.ashbis.navidadmod.NavidadMod;
import net.minecraft.client.Minecraft;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.Level;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.client.event.ViewportEvent;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;

/**
 * Ambiente navideño solo visual (cliente): copos cayendo alrededor del jugador y una niebla
 * suave azulada. No toca la generacion del mundo ni el clima del servidor.
 */
@Mod.EventBusSubscriber(modid = NavidadMod.MODID, bus = Mod.EventBusSubscriber.Bus.FORGE, value = Dist.CLIENT)
public final class ChristmasAmbience {
    private ChristmasAmbience() {
    }

    private static boolean active(Minecraft mc) {
        return com.ashbis.navidadmod.net.SnowState.serverSnow && ClientConfig.CHRISTMAS_MODE.get() && mc.level != null && mc.player != null
                && mc.level.dimension() == Level.OVERWORLD;
    }

    @SubscribeEvent
    public static void onTick(TickEvent.ClientTickEvent event) {
        if (event.phase != TickEvent.Phase.END) {
            return;
        }
        Minecraft mc = Minecraft.getInstance();
        if (!active(mc) || mc.isPaused()) {
            return;
        }
        int density = ClientConfig.SNOW_DENSITY.get();
        if (density <= 0 || mc.options.particles().get() == net.minecraft.client.ParticleStatus.MINIMAL) {
            return;
        }
        if (mc.options.particles().get() == net.minecraft.client.ParticleStatus.DECREASED) {
            density = (density + 1) / 2;
        }
        ClientLevel level = mc.level;
        LocalPlayer player = mc.player;
        RandomSource r = level.random;
        BlockPos.MutableBlockPos pos = new BlockPos.MutableBlockPos();
        for (int i = 0; i < density; i++) {
            double x = player.getX() + (r.nextDouble() - 0.5) * 36.0;
            double z = player.getZ() + (r.nextDouble() - 0.5) * 36.0;
            double y = player.getY() + 4.0 + r.nextDouble() * 10.0;
            pos.set(x, y, z);
            // solo donde el cielo esta despejado sobre el copo (no dentro de cuevas ni techos)
            if (!level.canSeeSky(pos)) {
                continue;
            }
            level.addParticle(ParticleTypes.SNOWFLAKE, x, y, z,
                    (r.nextDouble() - 0.5) * 0.02, -0.04 - r.nextDouble() * 0.03, (r.nextDouble() - 0.5) * 0.02);
        }
    }

    @SubscribeEvent
    public static void onFogColor(ViewportEvent.ComputeFogColor event) {
        Minecraft mc = Minecraft.getInstance();
        if (!active(mc) || !ClientConfig.SOFT_FOG.get()) {
            return;
        }
        if (mc.level.canSeeSky(mc.player.blockPosition().above())) {
            float t = 0.22F;
            event.setRed(event.getRed() + (0.80F - event.getRed()) * t);
            event.setGreen(event.getGreen() + (0.90F - event.getGreen()) * t);
            event.setBlue(event.getBlue() + (1.00F - event.getBlue()) * t);
        }
    }
}
