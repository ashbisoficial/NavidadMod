package com.ashbis.navidadmod.item;

import com.ashbis.navidadmod.block.WreathDoorBlock;
import com.ashbis.navidadmod.registry.ModBlocks;
import net.minecraft.core.BlockPos;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.context.UseOnContext;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.DoorBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.DoubleBlockHalf;

/** Corona: en una puerta se cuelga de ella (y sigue su movimiento); en una pared se coloca como decoracion. */
public class WreathItem extends BlockItem {
    private final int variant;

    public WreathItem(Block block, Properties props, int variant) {
        super(block, props);
        this.variant = variant;
    }

    @Override
    public InteractionResult onItemUseFirst(ItemStack stack, UseOnContext ctx) {
        Level level = ctx.getLevel();
        BlockPos pos = ctx.getClickedPos();
        BlockState st = level.getBlockState(pos);
        Block wreathTrap = ModBlocks.wreathTrapdoorFor(st.getBlock());
        if (wreathTrap != null) {
            if (!level.isClientSide) {
                com.ashbis.navidadmod.block.WreathTrapdoorBlock.swap(level, pos, wreathTrap, variant);
                level.playSound(null, pos, SoundEvents.GRASS_PLACE, SoundSource.BLOCKS, 1.0F, 1.0F);
                if (ctx.getPlayer() == null || !ctx.getPlayer().getAbilities().instabuild) {
                    stack.shrink(1);
                }
            }
            return InteractionResult.sidedSuccess(level.isClientSide);
        }
        Block wreathDoor = ModBlocks.wreathDoorFor(st.getBlock());
        if (wreathDoor == null) {
            return InteractionResult.PASS;
        }
        if (!level.isClientSide) {
            BlockPos lower = st.getValue(DoorBlock.HALF) == DoubleBlockHalf.LOWER ? pos : pos.below();
            if (!level.getBlockState(lower.above()).is(st.getBlock()) || !level.getBlockState(lower).is(st.getBlock())) {
                return InteractionResult.PASS;
            }
            WreathDoorBlock.swap(level, lower, wreathDoor, variant);
            level.playSound(null, lower, SoundEvents.GRASS_PLACE, SoundSource.BLOCKS, 1.0F, 1.0F);
            if (ctx.getPlayer() == null || !ctx.getPlayer().getAbilities().instabuild) {
                stack.shrink(1);
            }
        }
        return InteractionResult.sidedSuccess(level.isClientSide);
    }
}
