package com.ashbis.navidadmod.mail;

import com.ashbis.navidadmod.DecoSpec;
import com.ashbis.navidadmod.NavidadMod;
import com.ashbis.navidadmod.block.DecoBlock;
import com.mojang.brigadier.arguments.StringArgumentType;
import net.minecraft.ChatFormatting;
import net.minecraft.core.BlockPos;
import net.minecraft.network.chat.ClickEvent;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.MutableComponent;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.commands.Commands;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraftforge.event.RegisterCommandsEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;

import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;

/**
 * Buzon de envio. Click sin objeto: lista los buzones (clic en un nombre para elegir destino).
 * Click con un objeto en la mano: lo envia al destino elegido.
 */
@Mod.EventBusSubscriber(modid = NavidadMod.MODID, bus = Mod.EventBusSubscriber.Bus.FORGE)
public class SendBoxBlock extends DecoBlock {
    private static final Map<UUID, String> DEST = new HashMap<>();

    public SendBoxBlock(Properties props, DecoSpec spec) {
        super(props, spec);
    }

    private static void showList(ServerPlayer sp) {
        List<MailStore.Box> boxes = MailStore.get(sp.server).all();
        if (boxes.isEmpty()) {
            sp.displayClientMessage(Component.literal("Aún no hay buzones con nombre."), false);
            return;
        }
        sp.displayClientMessage(Component.literal("Elige el buzón de destino (clic en el nombre):")
                .withStyle(ChatFormatting.GOLD), false);
        for (MailStore.Box b : boxes) {
            MutableComponent c = Component.literal(" [" + b.name + "]").withStyle(s -> s
                    .withColor(ChatFormatting.GREEN).withUnderlined(true)
                    .withClickEvent(new ClickEvent(ClickEvent.Action.RUN_COMMAND, "/buzon destino " + b.name)));
            sp.displayClientMessage(c, false);
        }
    }

    @Override
    public InteractionResult use(BlockState state, Level level, BlockPos pos, Player player, InteractionHand hand,
                                 BlockHitResult hit) {
        if (level.isClientSide) {
            return InteractionResult.SUCCESS;
        }
        if (!(player instanceof ServerPlayer sp)) {
            return InteractionResult.PASS;
        }
        MailStore store = MailStore.get(sp.server);
        ItemStack held = sp.getItemInHand(hand);
        String dest = DEST.get(sp.getUUID());
        MailStore.Box box = dest == null ? null : store.byName(dest);
        if (held.isEmpty() || box == null) {
            if (dest != null && box == null) {
                DEST.remove(sp.getUUID());
                sp.displayClientMessage(Component.literal("Ese buzón ya no existe."), false);
            }
            if (box != null) {
                sp.displayClientMessage(Component.literal("Destino: \"" + box.name
                        + "\". Toma el objeto en la mano y haz clic aquí para enviarlo. Para cambiar de destino, escribe /buzon"), true);
            }
            if (box == null) {
                showList(sp);
            }
            return InteractionResult.CONSUME;
        }
        ItemStack send = held.copy();
        if (!store.deliver(box, send)) {
            sp.displayClientMessage(Component.literal("El buzón \"" + box.name + "\" está lleno."), true);
            return InteractionResult.CONSUME;
        }
        sp.setItemInHand(hand, ItemStack.EMPTY);
        sp.displayClientMessage(Component.literal("Enviado a \"" + box.name + "\"."), true);
        return InteractionResult.CONSUME;
    }

    @SubscribeEvent
    public static void commands(RegisterCommandsEvent e) {
        e.getDispatcher().register(Commands.literal("buzon")
                .then(Commands.literal("destino")
                        .then(Commands.argument("nombre", StringArgumentType.greedyString()).executes(c -> {
                            ServerPlayer sp = c.getSource().getPlayerOrException();
                            String n = StringArgumentType.getString(c, "nombre");
                            MailStore.Box b = MailStore.get(sp.server).byName(n);
                            if (b == null) {
                                c.getSource().sendFailure(Component.literal("No existe ese buzón."));
                                return 0;
                            }
                            DEST.put(sp.getUUID(), b.name);
                            c.getSource().sendSuccess(() -> Component.literal("Destino: \"" + b.name
                                    + "\". Ahora toma el objeto y haz clic en el buzón de envío."), false);
                            return 1;
                        })))
                .executes(c -> {
                    showList(c.getSource().getPlayerOrException());
                    return 1;
                }));
    }
}
