package com.ashbis.navidadmod.mail;

import com.ashbis.navidadmod.DecoSpec;
import com.ashbis.navidadmod.block.DecoBlock;
import net.minecraft.core.BlockPos;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.BlockHitResult;

import java.util.List;

/** Buzon: click derecho recoge las cartas que te enviaron. Para enviar: /buzon enviar <jugador>. */
public class MailboxBlock extends DecoBlock {
    public MailboxBlock(Properties props, DecoSpec spec) {
        super(props, spec);
    }

    @Override
    public InteractionResult use(BlockState state, Level level, BlockPos pos, Player player, InteractionHand hand,
                                 BlockHitResult hit) {
        if (level.isClientSide) {
            return InteractionResult.SUCCESS;
        }
        if (player instanceof ServerPlayer sp) {
            collect(sp, true);
        }
        return InteractionResult.CONSUME;
    }

    public static void collect(ServerPlayer sp, boolean verbose) {
        List<ItemStack> items = MailStore.get(sp.server).takeAll(sp.getUUID());
        if (items.isEmpty()) {
            if (verbose) {
                sp.displayClientMessage(Component.literal("No tienes cartas en el buzón. "
                        + "Para enviar algo: /buzon enviar <jugador> con el objeto en la mano."), true);
            }
            return;
        }
        for (ItemStack st : items) {
            if (!sp.getInventory().add(st)) {
                sp.drop(st, false);
            }
        }
        sp.displayClientMessage(Component.literal("Recogiste " + items.size() + " envío(s) del buzón."), false);
    }
}
