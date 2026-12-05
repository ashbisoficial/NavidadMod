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

/** Coloca el arbol completo (segun su tamaño) con un solo item. */
public class ChristmasTreeItem extends BlockItem {
    public ChristmasTreeItem(Block block, Properties properties) {
        super(block, properties);
    }

    @Override
    public InteractionResult place(BlockPlaceContext ctx) {
        Level level = ctx.getLevel();
        BlockPos origin = ctx.getClickedPos();
        Player player = ctx.getPlayer();
        ChristmasTreeBlock tree = (ChristmasTreeBlock) this.getBlock();
        int c = tree.center();
        if (!ctx.canPlace()) {
            return InteractionResult.FAIL;
        }
        for (int l = 0; l < tree.treeHeight(); l++) {
            for (int dx = 0; dx < tree.treeWidth(); dx++) {
                for (int dz = 0; dz < tree.treeWidth(); dz++) {
                    if (!tree.hasCell(l, dx, dz)) {
                        continue;
                    }
                    BlockPos p = origin.offset(dx - c, l, dz - c);
                    if (level.isOutsideBuildHeight(p) || !level.getBlockState(p).canBeReplaced()) {
                        return InteractionResult.FAIL;
                    }
                }
            }
        }
        if (!level.isClientSide) {
            for (int l = 0; l < tree.treeHeight(); l++) {
                for (int dx = 0; dx < tree.treeWidth(); dx++) {
                    for (int dz = 0; dz < tree.treeWidth(); dz++) {
                        if (!tree.hasCell(l, dx, dz)) {
                            continue;
                        }
                        BlockState st = tree.defaultBlockState()
                                .setValue(ChristmasTreeBlock.LAYER, l)
                                .setValue(ChristmasTreeBlock.DX, dx)
                                .setValue(ChristmasTreeBlock.DZ, dz);
                        level.setBlock(origin.offset(dx - c, l, dz - c), st, Block.UPDATE_ALL);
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
