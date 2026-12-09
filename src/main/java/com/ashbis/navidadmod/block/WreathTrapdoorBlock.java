package com.ashbis.navidadmod.block;

import com.ashbis.navidadmod.registry.ModItems;
import net.minecraft.core.BlockPos;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.TrapDoorBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.BlockSetType;
import net.minecraft.world.phys.BlockHitResult;

/** Trampilla vanilla con corona navideña (mismos 6 acabados que la puerta). Agachado + mano vacia: la quita. */
public class WreathTrapdoorBlock extends TrapDoorBlock {
    private final Block vanilla;

    public WreathTrapdoorBlock(Properties props, Block vanilla, BlockSetType type) {
        super(props, type);
        this.vanilla = vanilla;
        registerDefaultState(defaultBlockState().setValue(WreathDoorBlock.VARIANT, 0));
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
        super.createBlockStateDefinition(builder);
        builder.add(WreathDoorBlock.VARIANT);
    }

    /** Cambia la trampilla por 'target' conservando facing/half/open/powered/waterlogged. */
    public static void swap(Level level, BlockPos pos, Block target, int variant) {
        BlockState old = level.getBlockState(pos);
        BlockState st = target.defaultBlockState()
                .setValue(FACING, old.getValue(FACING))
                .setValue(HALF, old.getValue(HALF))
                .setValue(OPEN, old.getValue(OPEN))
                .setValue(POWERED, old.getValue(POWERED))
                .setValue(WATERLOGGED, old.getValue(WATERLOGGED));
        if (st.hasProperty(WreathDoorBlock.VARIANT)) {
            st = st.setValue(WreathDoorBlock.VARIANT, variant);
        }
        level.setBlock(pos, st, Block.UPDATE_ALL);
    }

    @Override
    public InteractionResult use(BlockState state, Level level, BlockPos pos, Player player,
                                 InteractionHand hand, BlockHitResult hit) {
        if (player.isShiftKeyDown() && player.getItemInHand(hand).isEmpty()) {
            if (!level.isClientSide) {
                int variant = state.getValue(WreathDoorBlock.VARIANT);
                swap(level, pos, vanilla, 0);
                Block.popResource(level, pos, new ItemStack(ModItems.WREATH_ITEMS.get(variant).get()));
                level.playSound(null, pos, SoundEvents.GRASS_BREAK, SoundSource.BLOCKS, 1.0F, 1.0F);
            }
            return InteractionResult.sidedSuccess(level.isClientSide);
        }
        return super.use(state, level, pos, player, hand, hit);
    }

    @Override
    public ItemStack getCloneItemStack(BlockGetter level, BlockPos pos, BlockState state) {
        return new ItemStack(vanilla);
    }
}
