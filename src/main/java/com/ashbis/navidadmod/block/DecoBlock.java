package com.ashbis.navidadmod.block;

import com.ashbis.navidadmod.DecoSpec;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.LevelAccessor;
import net.minecraft.world.level.LevelReader;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.HorizontalDirectionalBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.DirectionProperty;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.VoxelShape;

/** Decoracion generica: de suelo (mira hacia el jugador) o de pared (cuelga de la pared). */
public class DecoBlock extends Block {
    public static final DirectionProperty FACING = HorizontalDirectionalBlock.FACING;
    private final DecoSpec spec;
    private final VoxelShape[] shapes = new VoxelShape[4];

    public DecoBlock(Properties props, DecoSpec spec) {
        super(props);
        this.spec = spec;
        registerDefaultState(stateDefinition.any().setValue(FACING, Direction.NORTH));
        for (int k = 0; k < 4; k++) {
            double x1 = spec.x1(), z1 = spec.z1(), x2 = spec.x2(), z2 = spec.z2();
            for (int i = 0; i < k; i++) {
                double nx1 = 16 - z2, nx2 = 16 - z1, nz1 = x1, nz2 = x2;
                x1 = nx1;
                x2 = nx2;
                z1 = nz1;
                z2 = nz2;
            }
            shapes[k] = Block.box(x1, spec.y1(), z1, x2, spec.y2(), z2);
        }
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
        builder.add(FACING);
    }

    @Override
    public VoxelShape getShape(BlockState state, BlockGetter g, BlockPos p, CollisionContext c) {
        int k = (state.getValue(FACING).get2DDataValue() + 2) % 4;
        return shapes[k];
    }

    @Override
    public BlockState getStateForPlacement(BlockPlaceContext ctx) {
        if (spec.wall()) {
            Direction face = ctx.getClickedFace();
            if (face.getAxis().isVertical()) {
                return null;
            }
            BlockState st = defaultBlockState().setValue(FACING, face);
            return st.canSurvive(ctx.getLevel(), ctx.getClickedPos()) ? st : null;
        }
        return defaultBlockState().setValue(FACING, ctx.getHorizontalDirection().getOpposite());
    }

    @Override
    public boolean canSurvive(BlockState state, LevelReader level, BlockPos pos) {
        if (!spec.wall()) {
            return true;
        }
        Direction f = state.getValue(FACING);
        BlockPos support = pos.relative(f.getOpposite());
        return level.getBlockState(support).isFaceSturdy(level, support, f);
    }

    @Override
    public BlockState updateShape(BlockState state, Direction dir, BlockState neighbor, LevelAccessor level,
                                  BlockPos pos, BlockPos neighborPos) {
        if (spec.wall() && dir == state.getValue(FACING).getOpposite() && !state.canSurvive(level, pos)) {
            return Blocks.AIR.defaultBlockState();
        }
        return super.updateShape(state, dir, neighbor, level, pos, neighborPos);
    }
}
