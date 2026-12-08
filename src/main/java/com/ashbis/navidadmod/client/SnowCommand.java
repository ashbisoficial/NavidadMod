package com.ashbis.navidadmod.client;

import com.ashbis.navidadmod.ClientConfig;
import com.ashbis.navidadmod.NavidadMod;
import com.mojang.brigadier.arguments.IntegerArgumentType;
import net.minecraft.commands.Commands;
import net.minecraft.network.chat.Component;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.client.event.RegisterClientCommandsEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;

/** Comando solo del cliente: /nieve on | off | densidad <0-20> | niebla on|off */
@Mod.EventBusSubscriber(modid = NavidadMod.MODID, bus = Mod.EventBusSubscriber.Bus.FORGE, value = Dist.CLIENT)
public final class SnowCommand {
    private SnowCommand() {
    }

    private static int msg(net.minecraft.commands.CommandSourceStack s, String text) {
        s.sendSuccess(() -> Component.literal(text), false);
        return 1;
    }

    @SubscribeEvent
    public static void register(RegisterClientCommandsEvent e) {
        e.getDispatcher().register(Commands.literal("nieve")
                .then(Commands.literal("on").executes(c -> {
                    ClientConfig.CHRISTMAS_MODE.set(true);
                    ClientConfig.CHRISTMAS_MODE.save();
                    return msg(c.getSource(), "Nieve activada.");
                }))
                .then(Commands.literal("off").executes(c -> {
                    ClientConfig.CHRISTMAS_MODE.set(false);
                    ClientConfig.CHRISTMAS_MODE.save();
                    return msg(c.getSource(), "Nieve desactivada.");
                }))
                .then(Commands.literal("densidad")
                        .then(Commands.argument("valor", IntegerArgumentType.integer(0, 20)).executes(c -> {
                            int v = IntegerArgumentType.getInteger(c, "valor");
                            ClientConfig.SNOW_DENSITY.set(v);
                            ClientConfig.SNOW_DENSITY.save();
                            return msg(c.getSource(), "Densidad de nieve: " + v);
                        })))
                .then(Commands.literal("niebla")
                        .then(Commands.literal("on").executes(c -> {
                            ClientConfig.SOFT_FOG.set(true);
                            ClientConfig.SOFT_FOG.save();
                            return msg(c.getSource(), "Niebla suave activada.");
                        }))
                        .then(Commands.literal("off").executes(c -> {
                            ClientConfig.SOFT_FOG.set(false);
                            ClientConfig.SOFT_FOG.save();
                            return msg(c.getSource(), "Niebla suave desactivada.");
                        }))));
    }
}
