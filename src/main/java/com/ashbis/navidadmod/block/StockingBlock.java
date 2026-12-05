package com.ashbis.navidadmod.block;

import com.ashbis.navidadmod.DecoSpec;
import com.ashbis.navidadmod.registry.ModBlocks;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.LevelAccessor;
import net.minecraft.world.level.LevelReader;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.BooleanProperty;

/**
 * Calcetin navideño: cuelga de una pared o de una guirnalda (click en la cara inferior de la guirnalda).
 * Si cuelga de una guirnalda se dibuja con su cuerda hasta ella y no necesita pared.
 */
public class StockingBlock extends DecoBlock {
    public static final BooleanProperty HANG = BooleanProperty.create("hang");

    public StockingBlock(Properties props, DecoSpec spec) {
        super(props, spec);
        registerDefaultState(defaultBlockState().setValue(HANG, false));
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
        builder.add(FACING, HANG);
    }

    private static boolean isGarland(BlockState s) {
        return s.getBlock() == ModBlocks.DECOS.get("garland").get();
    }

    private static boolean hangsFromGarland(BlockGetter level, BlockPos pos, BlockState state) {
        BlockState above = level.getBlockState(pos.above());
        return isGarland(above) && above.getValue(FACING) == state.getValue(FACING);
    }

    @Override
    public BlockState getStateForPlacement(BlockPlaceContext ctx) {
        BlockPos pos = ctx.getClickedPos();
        BlockState above = ctx.getLevel().getBlockState(pos.above());
        if (ctx.getClickedFace() == Direction.DOWN && isGarland(above)) {
            return defaultBlockState().setValue(FACING, above.getValue(FACING)).setValue(HANG, true);
        }
        BlockState base = super.getStateForPlacement(ctx);
        if (base == null) {
            return null;
        }
        return base.setValue(HANG, isGarland(above) && above.getValue(FACING) == base.getValue(FACING));
    }

    @Override
    public boolean canSurvive(BlockState state, LevelReader level, BlockPos pos) {
        return super.canSurvive(state, level, pos) || hangsFromGarland(level, pos, state);
    }

    @Override
    public BlockState updateShape(BlockState state, Direction dir, BlockState neighbor, LevelAccessor level,
                                  BlockPos pos, BlockPos neighborPos) {
        BlockState st = super.updateShape(state, dir, neighbor, level, pos, neighborPos);
        if (st.is(this) && dir == Direction.UP) {
            st = st.setValue(HANG, isGarland(neighbor) && neighbor.getValue(FACING) == st.getValue(FACING));
            if (!st.canSurvive(level, pos)) {
                return net.minecraft.world.level.block.Blocks.AIR.defaultBlockState();
            }
        }
        return st;
    }
}
