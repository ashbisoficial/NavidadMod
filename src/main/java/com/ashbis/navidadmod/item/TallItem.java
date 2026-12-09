package com.ashbis.navidadmod.item;

import com.ashbis.navidadmod.block.TallBlock;
import net.minecraft.core.BlockPos;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;

/** Coloca todas las partes (alto) de una decoracion grande con un solo item. */
public class TallItem extends BlockItem {
    public TallItem(Block block, Properties properties) {
        super(block, properties);
    }

    @Override
    public InteractionResult place(BlockPlaceContext ctx) {
        Level level = ctx.getLevel();
        BlockPos pos = ctx.getClickedPos();
        TallBlock tall = (TallBlock) this.getBlock();
        if (!ctx.canPlace()) {
            return InteractionResult.FAIL;
        }
        // las cascadas cuelgan hacia abajo desde el bloque clickeado; el resto crece hacia arriba
        BlockPos origin = tall.isCascade() ? pos.below(tall.parts() - 1) : pos;
        for (int i = 0; i < tall.parts(); i++) {
            BlockPos p = origin.above(i);
            if (level.isOutsideBuildHeight(p) || (!p.equals(pos) && !level.getBlockState(p).canBeReplaced())) {
                return InteractionResult.FAIL;
            }
        }
        BlockState base = tall.getStateForPlacement(ctx);
        if (base == null) {
            return InteractionResult.FAIL;
        }
        if (!level.isClientSide) {
            for (int i = 0; i < tall.parts(); i++) {
                level.setBlock(origin.above(i), base.setValue(TallBlock.PART, i), Block.UPDATE_ALL);
            }
            if (tall instanceof com.ashbis.navidadmod.mail.MailboxBlock mb) {
                mb.named(level, origin, ctx.getItemInHand(), ctx.getPlayer());
            }
            level.playSound(null, pos, base.getSoundType().getPlaceSound(), SoundSource.BLOCKS, 1.0F, 0.9F);
            if (ctx.getPlayer() == null || !ctx.getPlayer().getAbilities().instabuild) {
                ctx.getItemInHand().shrink(1);
            }
        }
        return InteractionResult.sidedSuccess(level.isClientSide);
    }
}
