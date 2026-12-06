package com.ashbis.navidadmod.block;

import com.ashbis.navidadmod.TallSpec;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.HorizontalDirectionalBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.DirectionProperty;
import net.minecraft.world.level.block.state.properties.IntegerProperty;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.VoxelShape;

/** Decoracion grande de 1x1 en planta y hasta 3 bloques de alto (inflables, faroles, bastones, renos...). */
public class TallBlock extends Block {
    public static final DirectionProperty FACING = HorizontalDirectionalBlock.FACING;
    public static final IntegerProperty PART = IntegerProperty.create("part", 0, 2);

    private static boolean suppressDrop = false;

    private final TallSpec spec;
    private final VoxelShape[] shapes = new VoxelShape[3];

    public TallBlock(Properties props, TallSpec spec) {
        super(props);
        this.spec = spec;
        registerDefaultState(stateDefinition.any().setValue(FACING, Direction.NORTH).setValue(PART, 0));
        for (int p = 0; p < spec.parts(); p++) {
            double h = spec.halfs()[p];
            shapes[p] = Block.box(8 - h, 0, 8 - h, 8 + h, Math.max(1.0, spec.tops()[p]), 8 + h);
        }
    }

    public int parts() {
        return spec.parts();
    }

    /** Cascadas de luces: se cuelgan de una pared desde el bloque clickeado hacia abajo y no tienen colision. */
    public boolean isCascade() {
        return spec.name().startsWith("cascade_");
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
        builder.add(FACING, PART);
    }

    @Override
    public VoxelShape getShape(BlockState s, BlockGetter g, BlockPos p, CollisionContext c) {
        if (isCascade()) {
            return switch (s.getValue(FACING)) {
                case EAST -> Block.box(0, 0, 0, 3, 16, 16);
                case SOUTH -> Block.box(0, 0, 0, 16, 16, 3);
                case WEST -> Block.box(13, 0, 0, 16, 16, 16);
                default -> Block.box(0, 0, 13, 16, 16, 16);
            };
        }
        VoxelShape sh = shapes[Math.min(s.getValue(PART), 2)];
        return sh == null ? Block.box(4, 0, 4, 12, 16, 12) : sh;
    }

    @Override
    public BlockState getStateForPlacement(BlockPlaceContext ctx) {
        return defaultBlockState().setValue(FACING, ctx.getHorizontalDirection().getOpposite()).setValue(PART, 0);
    }

    @Override
    public void playerWillDestroy(Level level, BlockPos pos, BlockState state, Player player) {
        if (!level.isClientSide) {
            if (!player.isCreative()) {
                Block.popResource(level, pos, new ItemStack(this.asItem()));
            }
            suppressDrop = true;
            try {
                removeAll(level, pos, state);
            } finally {
                suppressDrop = false;
            }
        }
        super.playerWillDestroy(level, pos, state, player);
    }

    @Override
    public void onRemove(BlockState state, Level level, BlockPos pos, BlockState newState, boolean moving) {
        if (!state.is(newState.getBlock()) && !level.isClientSide) {
            if (!suppressDrop && isIntact(level, pos, state)) {
                Block.popResource(level, pos, new ItemStack(this.asItem()));
            }
            removeAll(level, pos, state);
        }
        super.onRemove(state, level, pos, newState, moving);
    }

    private boolean isIntact(Level level, BlockPos pos, BlockState state) {
        BlockPos base = pos.below(state.getValue(PART));
        for (int i = 0; i < spec.parts(); i++) {
            BlockPos p = base.above(i);
            if (!p.equals(pos) && !level.getBlockState(p).is(this)) {
                return false;
            }
        }
        return true;
    }

    private void removeAll(Level level, BlockPos pos, BlockState state) {
        BlockPos base = pos.below(state.getValue(PART));
        for (int i = 0; i < spec.parts(); i++) {
            BlockPos p = base.above(i);
            if (!p.equals(pos) && level.getBlockState(p).is(this)) {
                level.setBlock(p, Blocks.AIR.defaultBlockState(), Block.UPDATE_ALL);
            }
        }
    }
}
