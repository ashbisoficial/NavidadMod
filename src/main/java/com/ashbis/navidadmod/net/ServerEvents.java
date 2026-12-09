package com.ashbis.navidadmod.net;

import com.ashbis.navidadmod.NavidadMod;
import com.ashbis.navidadmod.ServerConfig;
import com.mojang.brigadier.arguments.BoolArgumentType;
import net.minecraft.commands.Commands;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraftforge.event.RegisterCommandsEvent;
import net.minecraftforge.event.entity.player.PlayerEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;

/** /navidad nieve on|off (solo op nivel 2): enciende o apaga la nieve para todos. */
@Mod.EventBusSubscriber(modid = NavidadMod.MODID, bus = Mod.EventBusSubscriber.Bus.FORGE)
public final class ServerEvents {
    private ServerEvents() {
    }

    @SubscribeEvent
    public static void commands(RegisterCommandsEvent e) {
        e.getDispatcher().register(Commands.literal("navidad")
                .requires(s -> s.hasPermission(2))
                .then(Commands.literal("nieve")
                        .then(Commands.literal("on").executes(c -> set(c.getSource(), true)))
                        .then(Commands.literal("off").executes(c -> set(c.getSource(), false)))
                        .executes(c -> {
                            boolean on = ServerConfig.SNOW_ENABLED.get();
                            c.getSource().sendSuccess(() -> Component.literal(
                                    "Nieve del servidor: " + (on ? "activada" : "desactivada")), false);
                            return 1;
                        }))
                .then(Commands.literal("tormenta")
                        .then(Commands.literal("on").executes(c -> storm(c.getSource(), true)))
                        .then(Commands.literal("off").executes(c -> storm(c.getSource(), false)))));
    }

    private static int storm(net.minecraft.commands.CommandSourceStack src, boolean on) {
        ServerConfig.STORM_ENABLED.set(on);
        ServerConfig.STORM_ENABLED.save();
        ModNet.sendToAll();
        src.sendSuccess(() -> Component.literal("Tormenta de nieve " + (on ? "activada" : "desactivada")
                + " para todos." + (on && !ServerConfig.SNOW_ENABLED.get() ? " (la nieve esta apagada: usa /navidad nieve on)" : "")), true);
        return 1;
    }

    private static int set(net.minecraft.commands.CommandSourceStack src, boolean on) {
        ServerConfig.SNOW_ENABLED.set(on);
        ServerConfig.SNOW_ENABLED.save();
        ModNet.sendToAll();
        src.sendSuccess(() -> Component.literal("Nieve " + (on ? "activada" : "desactivada") + " para todos."), true);
        return 1;
    }

    @SubscribeEvent
    public static void login(PlayerEvent.PlayerLoggedInEvent e) {
        if (e.getEntity() instanceof ServerPlayer sp) {
            ModNet.sendTo(sp);
        }
    }
}
