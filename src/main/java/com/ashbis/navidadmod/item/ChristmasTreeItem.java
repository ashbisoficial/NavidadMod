package com.ashbis.navidadmod.item;

import com.ashbis.navidadmod.block.ChristmasTreeBlock;
import net.minecraft.core.BlockPos;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.SoundType;
import net.minecraft.world.level.block.state.BlockState;

/** Coloca el arbol completo: 3x3 de base y 4 de alto (36 bloques). */
public class ChristmasTreeItem extends BlockItem {
    public ChristmasTreeItem(Block block, Properties properties) {
        super(block, properties);
    }

    @Override
    public InteractionResult place(BlockPlaceContext ctx) {
        Level level = ctx.getLevel();
        BlockPos origin = ctx.getClickedPos();
        Player player = ctx.getPlayer();
        if (!ctx.canPlace()) {
            return InteractionResult.FAIL;
        }
        for (int l = 0; l < 4; l++) {
            for (int dx = 0; dx < 3; dx++) {
                for (int dz = 0; dz < 3; dz++) {
                    BlockPos p = origin.offset(dx - 1, l, dz - 1);
                    if (level.isOutsideBuildHeight(p) || !level.getBlockState(p).canBeReplaced()) {
                        return InteractionResult.FAIL;
                    }
                }
            }
        }
        if (!level.isClientSide) {
            for (int l = 0; l < 4; l++) {
                for (int dx = 0; dx < 3; dx++) {
                    for (int dz = 0; dz < 3; dz++) {
                        BlockState st = this.getBlock().defaultBlockState()
                                .setValue(ChristmasTreeBlock.LAYER, l)
                                .setValue(ChristmasTreeBlock.DX, dx)
                                .setValue(ChristmasTreeBlock.DZ, dz);
                        level.setBlock(origin.offset(dx - 1, l, dz - 1), st, Block.UPDATE_ALL);
                    }
                }
            }
            level.playSound(null, origin, SoundType.GRASS.getPlaceSound(), SoundSource.BLOCKS, 1.0F, 0.8F);
            if (player == null || !player.getAbilities().instabuild) {
                ctx.getItemInHand().shrink(1);
            }
        }
        return InteractionResult.sidedSuccess(level.isClientSide);
    }
}
