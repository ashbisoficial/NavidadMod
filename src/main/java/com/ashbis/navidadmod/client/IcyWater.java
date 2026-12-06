package com.ashbis.navidadmod.client;

import com.ashbis.navidadmod.NavidadMod;
import java.lang.reflect.Field;
import java.lang.reflect.InvocationTargetException;
import java.lang.reflect.Proxy;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.world.level.BlockAndTintGetter;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.material.FluidState;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.client.extensions.common.IClientFluidTypeExtensions;
import net.minecraftforge.common.ForgeMod;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fluids.FluidType;
import net.minecraftforge.fml.common.Mod;
import net.minecraftforge.fml.event.lifecycle.FMLClientSetupEvent;

/**
 * Agua con la orilla blanca: los bloques de agua que tocan tierra se tiñen casi de blanco (efecto de hielo en la
 * orilla); el resto del agua queda igual. Solo visual: reemplaza el tinte del agua en el cliente.
 */
@Mod.EventBusSubscriber(modid = NavidadMod.MODID, bus = Mod.EventBusSubscriber.Bus.MOD, value = Dist.CLIENT)
public final class IcyWater {
    private IcyWater() {
    }

    @SubscribeEvent
    public static void clientSetup(FMLClientSetupEvent event) {
        event.enqueueWork(IcyWater::install);
    }

    private static void install() {
        try {
            FluidType type = ForgeMod.WATER_TYPE.get();
            Field f = FluidType.class.getDeclaredField("renderProperties");
            f.setAccessible(true);
            Object cur = f.get(type);
            if (!(cur instanceof IClientFluidTypeExtensions orig)) {
                return;
            }
            Object proxy = Proxy.newProxyInstance(IcyWater.class.getClassLoader(),
                    new Class<?>[]{IClientFluidTypeExtensions.class}, (p, m, args) -> {
                        try {
                            Object r = m.invoke(orig, args);
                            if (m.getName().equals("getTintColor") && args != null && args.length == 3) {
                                return shore((FluidState) args[0], (BlockAndTintGetter) args[1], (BlockPos) args[2], (Integer) r);
                            }
                            return r;
                        } catch (InvocationTargetException e) {
                            throw e.getCause();
                        }
                    });
            f.set(type, proxy);
        } catch (Throwable t) {
            // si algo cambia en Forge, el agua simplemente queda con el tinte normal
        }
    }

    private static int shore(FluidState fs, BlockAndTintGetter level, BlockPos pos, int base) {
        for (Direction d : Direction.Plane.HORIZONTAL) {
            BlockPos n = pos.relative(d);
            BlockState st = level.getBlockState(n);
            if (st.getFluidState().isEmpty() && st.isFaceSturdy(level, n, d.getOpposite())) {
                return mix(base, 0xF4FAFF, 0.8F);
            }
        }
        return base;
    }

    private static int mix(int a, int b, float t) {
        int r = (int) (((a >> 16) & 255) * (1 - t) + ((b >> 16) & 255) * t);
        int g = (int) (((a >> 8) & 255) * (1 - t) + ((b >> 8) & 255) * t);
        int bl = (int) ((a & 255) * (1 - t) + (b & 255) * t);
        return 0xFF000000 | (r << 16) | (g << 8) | bl;
    }
}
