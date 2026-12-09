package com.ashbis.navidadmod.mail;

import com.ashbis.navidadmod.DecoSpec;
import com.ashbis.navidadmod.NavidadMod;
import com.ashbis.navidadmod.block.DecoBlock;
import net.minecraft.commands.Commands;
import net.minecraft.core.BlockPos;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.SimpleMenuProvider;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.inventory.ContainerLevelAccess;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraftforge.event.RegisterCommandsEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;
import net.minecraftforge.network.NetworkHooks;

import java.util.List;

/** Buzon de envio: click derecho abre la pantalla (elige buzon, pon el objeto, Enviar). */
@Mod.EventBusSubscriber(modid = NavidadMod.MODID, bus = Mod.EventBusSubscriber.Bus.FORGE)
public class SendBoxBlock extends DecoBlock {
    public SendBoxBlock(Properties props, DecoSpec spec) {
        super(props, spec);
    }

    @Override
    public InteractionResult use(BlockState state, Level level, BlockPos pos, Player player, InteractionHand hand,
                                 BlockHitResult hit) {
        if (level.isClientSide) {
            return InteractionResult.SUCCESS;
        }
        if (player instanceof ServerPlayer sp) {
            List<String> names = MailStore.get(sp.server).all().stream().map(b -> b.name).sorted(String.CASE_INSENSITIVE_ORDER).toList();
            NetworkHooks.openScreen(sp, new SimpleMenuProvider(
                    (id, inv, p) -> new SendBoxMenu(id, inv, names, ContainerLevelAccess.create(level, pos)),
                    Component.literal("Buzón de Envío")), buf -> {
                buf.writeVarInt(names.size());
                for (String n : names) {
                    buf.writeUtf(n);
                }
            });
        }
        return InteractionResult.CONSUME;
    }

    /** /buzon: lista de buzones (texto). */
    @SubscribeEvent
    public static void commands(RegisterCommandsEvent e) {
        e.getDispatcher().register(Commands.literal("buzon").executes(c -> {
            List<MailStore.Box> boxes = MailStore.get(c.getSource().getServer()).all();
            c.getSource().sendSuccess(() -> Component.literal(boxes.isEmpty() ? "No hay buzones con nombre."
                    : "Buzones: " + String.join(", ", boxes.stream().map(b -> b.name).toList())), false);
            return 1;
        }));
    }
}
