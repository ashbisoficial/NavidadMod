package com.ashbis.navidadmod.mail;

import com.ashbis.navidadmod.NavidadMod;
import com.ashbis.navidadmod.registry.ModBlocks;
import com.mojang.authlib.GameProfile;
import net.minecraft.commands.CommandSourceStack;
import net.minecraft.commands.Commands;
import net.minecraft.commands.arguments.GameProfileArgument;
import net.minecraft.core.BlockPos;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.item.ItemStack;
import net.minecraftforge.event.RegisterCommandsEvent;
import net.minecraftforge.event.entity.player.PlayerEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;

import java.util.Collection;

/** /buzon enviar <jugador>: envia el objeto de tu mano (cerca de un buzon). Funciona aunque el jugador no este conectado. */
@Mod.EventBusSubscriber(modid = NavidadMod.MODID, bus = Mod.EventBusSubscriber.Bus.FORGE)
public final class MailEvents {
    private MailEvents() {
    }

    @SubscribeEvent
    public static void commands(RegisterCommandsEvent e) {
        e.getDispatcher().register(Commands.literal("buzon")
                .then(Commands.literal("enviar")
                        .then(Commands.argument("jugador", GameProfileArgument.gameProfile())
                                .executes(c -> send(c.getSource(),
                                        GameProfileArgument.getGameProfiles(c, "jugador")))))
                .executes(c -> {
                    ServerPlayer sp = c.getSource().getPlayerOrException();
                    int n = MailStore.get(sp.server).count(sp.getUUID());
                    c.getSource().sendSuccess(() -> Component.literal(n == 0
                            ? "No tienes cartas pendientes."
                            : "Tienes " + n + " envío(s) esperando en un buzón."), false);
                    return 1;
                }));
    }

    private static boolean nearMailbox(ServerPlayer p) {
        var box = ModBlocks.DECOS.get("mailbox").get();
        BlockPos c = p.blockPosition();
        for (BlockPos q : BlockPos.betweenClosed(c.offset(-6, -3, -6), c.offset(6, 3, 6))) {
            if (p.level().getBlockState(q).is(box)) {
                return true;
            }
        }
        return false;
    }

    private static int send(CommandSourceStack src, Collection<GameProfile> targets) throws com.mojang.brigadier.exceptions.CommandSyntaxException {
        ServerPlayer p = src.getPlayerOrException();
        if (targets.size() != 1) {
            src.sendFailure(Component.literal("Indica un solo jugador."));
            return 0;
        }
        GameProfile target = targets.iterator().next();
        if (!nearMailbox(p)) {
            src.sendFailure(Component.literal("Debes estar cerca de un buzón (máx. 6 bloques)."));
            return 0;
        }
        ItemStack held = p.getMainHandItem();
        if (held.isEmpty()) {
            src.sendFailure(Component.literal("Sostén en la mano lo que quieres enviar."));
            return 0;
        }
        MailStore store = MailStore.get(p.server);
        if (!store.add(target.getId(), held.copy())) {
            src.sendFailure(Component.literal("El buzón de " + target.getName() + " está lleno."));
            return 0;
        }
        p.setItemInHand(InteractionHand.MAIN_HAND, ItemStack.EMPTY);
        src.sendSuccess(() -> Component.literal("Enviaste el paquete a " + target.getName() + "."), false);
        ServerPlayer online = p.server.getPlayerList().getPlayer(target.getId());
        if (online != null) {
            online.displayClientMessage(Component.literal(p.getGameProfile().getName()
                    + " te envió un paquete. Recógelo en un buzón (click derecho)."), false);
        }
        return 1;
    }

    @SubscribeEvent
    public static void login(PlayerEvent.PlayerLoggedInEvent e) {
        if (e.getEntity() instanceof ServerPlayer sp) {
            int n = MailStore.get(sp.server).count(sp.getUUID());
            if (n > 0) {
                sp.displayClientMessage(Component.literal("Tienes " + n
                        + " envío(s) esperando en un buzón navideño."), false);
            }
        }
    }
}
