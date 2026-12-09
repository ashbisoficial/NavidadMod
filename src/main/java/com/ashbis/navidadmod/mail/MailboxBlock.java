package com.ashbis.navidadmod.mail;

import com.ashbis.navidadmod.TallSpec;
import com.ashbis.navidadmod.block.TallBlock;
import net.minecraft.core.BlockPos;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.BlockHitResult;

import java.util.List;

/**
 * Buzon con nombre. Ponle nombre con una etiqueta (name tag) renombrada, o renombrando el bloque en un
 * yunque antes de colocarlo. Click derecho: recoge lo que le enviaron (cualquier jugador).
 */
public class MailboxBlock extends TallBlock {
    public MailboxBlock(Properties props, TallSpec spec) {
        super(props, spec);
    }

    private static String dim(Level l) {
        return l.dimension().location().toString();
    }

    /** Intenta nombrar el buzon; devuelve mensaje de resultado. */
    static String tryName(ServerLevel level, BlockPos pos, String raw) {
        String name = raw.trim();
        if (name.isEmpty()) {
            return "El nombre está vacío.";
        }
        if (name.length() > MailStore.MAX_NAME) {
            return "El nombre es muy largo (máx. " + MailStore.MAX_NAME + " letras).";
        }
        if (!MailStore.get(level.getServer()).name(dim(level), pos.asLong(), name)) {
            return "Ya existe un buzón llamado \"" + name + "\". Elige otro nombre.";
        }
        return "Buzón nombrado: " + name;
    }

    /** Lo llama TallItem al colocar: si el item tiene nombre (yunque), nombra el buzon. */
    public void named(Level level, BlockPos base, ItemStack stack, LivingEntity placer) {
        if (level instanceof ServerLevel sl && stack.hasCustomHoverName()) {
            String msg = tryName(sl, base, stack.getHoverName().getString());
            if (placer instanceof ServerPlayer sp) {
                sp.displayClientMessage(Component.literal(msg), true);
            }
        }
    }

    @Override
    public InteractionResult use(BlockState state, Level level, BlockPos pos, Player player, InteractionHand hand,
                                 BlockHitResult hit) {
        if (level.isClientSide) {
            return InteractionResult.SUCCESS;
        }
        pos = pos.below(state.getValue(PART));
        if (!(player instanceof ServerPlayer sp) || !(level instanceof ServerLevel sl)) {
            return InteractionResult.PASS;
        }
        ItemStack held = player.getItemInHand(hand);
        if (held.is(Items.NAME_TAG) && held.hasCustomHoverName()) {
            String msg = tryName(sl, pos, held.getHoverName().getString());
            if (msg.startsWith("Buzón nombrado") && !player.getAbilities().instabuild) {
                held.shrink(1);
            }
            sp.displayClientMessage(Component.literal(msg), true);
            return InteractionResult.CONSUME;
        }
        MailStore store = MailStore.get(sl.getServer());
        MailStore.Box box = store.byPos(dim(level), pos.asLong());
        if (box == null) {
            sp.displayClientMessage(Component.literal("Este buzón no tiene nombre. Usa una etiqueta (name tag) "
                    + "renombrada en un yunque, o renombra el bloque en un yunque y vuelve a colocarlo."), true);
            return InteractionResult.CONSUME;
        }
        List<ItemStack> items = store.takeAll(box);
        if (items.isEmpty()) {
            sp.displayClientMessage(Component.literal("Buzón \"" + box.name + "\": vacío."), true);
            return InteractionResult.CONSUME;
        }
        for (ItemStack st : items) {
            if (!sp.getInventory().add(st)) {
                sp.drop(st, false);
            }
        }
        sp.displayClientMessage(Component.literal("Buzón \"" + box.name + "\": recogiste " + items.size() + " envío(s)."), false);
        return InteractionResult.CONSUME;
    }

    @Override
    public void onRemove(BlockState state, Level level, BlockPos pos, BlockState newState, boolean moving) {
        if (!level.isClientSide && !state.is(newState.getBlock())) {
            BlockPos base = pos.below(state.getValue(PART));
            for (ItemStack st : MailStore.get(((ServerLevel) level).getServer()).removeBox(dim(level), base.asLong())) {
                Block.popResource(level, pos, st);
            }
        }
        super.onRemove(state, level, pos, newState, moving);
    }
}
