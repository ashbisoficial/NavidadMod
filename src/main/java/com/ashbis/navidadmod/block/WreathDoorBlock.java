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
import net.minecraft.world.level.block.DoorBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.IntegerProperty;
import net.minecraft.world.level.block.state.properties.BlockSetType;
import net.minecraft.world.level.block.state.properties.DoubleBlockHalf;
import net.minecraft.world.phys.BlockHitResult;

/**
 * Puerta vanilla con una corona navidena. Es una puerta normal (abre/cierra, redstone, etc.) cuyo modelo incluye
 * la corona en ambas caras del panel, asi que la corona siempre sigue el movimiento de la puerta.
 * Agachado + mano vacia: quita la corona y devuelve la puerta normal.
 */
public class WreathDoorBlock extends DoorBlock {
    /** Acabado de la corona: 0 normal, 1 nevada, 2 blanca, 3 rosada, 4 celeste, 5 negra. */
    public static final IntegerProperty VARIANT = IntegerProperty.create("variant", 0, 5);

    private final Block vanilla;

    public WreathDoorBlock(Properties props, Block vanilla, BlockSetType type) {
        super(props, type);
        this.vanilla = vanilla;
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
        super.createBlockStateDefinition(builder);
        builder.add(VARIANT);
    }

    public Block vanilla() {
        return vanilla;
    }

    /** Cambia las dos mitades de una puerta por 'target' conservando facing/open/hinge/powered. */
    public static void swap(Level level, BlockPos lower, Block target, int variant) {
        for (int i = 0; i < 2; i++) {
            BlockPos p = lower.above(i);
            BlockState old = level.getBlockState(p);
            BlockState st = target.defaultBlockState()
                    .setValue(DoorBlock.FACING, old.getValue(DoorBlock.FACING))
                    .setValue(DoorBlock.OPEN, old.getValue(DoorBlock.OPEN))
                    .setValue(DoorBlock.HINGE, old.getValue(DoorBlock.HINGE))
                    .setValue(DoorBlock.POWERED, old.getValue(DoorBlock.POWERED))
                    .setValue(DoorBlock.HALF, old.getValue(DoorBlock.HALF));
            if (st.hasProperty(VARIANT)) {
                st = st.setValue(VARIANT, variant);
            }
            level.setBlock(p, st, Block.UPDATE_CLIENTS | Block.UPDATE_KNOWN_SHAPE);
        }
    }

    @Override
    public InteractionResult use(BlockState state, Level level, BlockPos pos, Player player,
                                 InteractionHand hand, BlockHitResult hit) {
        if (player.isShiftKeyDown() && player.getItemInHand(hand).isEmpty()) {
            if (!level.isClientSide) {
                BlockPos lower = state.getValue(HALF) == DoubleBlockHalf.LOWER ? pos : pos.below();
                int variant = state.getValue(VARIANT);
                swap(level, lower, vanilla, 0);
                Block.popResource(level, lower, new ItemStack(ModItems.WREATH_ITEMS.get(variant).get()));
                level.playSound(null, lower, SoundEvents.GRASS_BREAK, SoundSource.BLOCKS, 1.0F, 1.0F);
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
