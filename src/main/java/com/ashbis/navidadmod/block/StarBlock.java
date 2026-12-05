package com.ashbis.navidadmod.block;

import net.minecraft.core.BlockPos;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.VoxelShape;

/** Estrella de navidad: se coloca en la punta del arbol (o donde quieras). */
public class StarBlock extends Block {
    private static final VoxelShape SHAPE = Block.box(2, 0, 6, 14, 13, 10);

    public StarBlock(Properties props) {
        super(props);
    }

    @Override
    public VoxelShape getShape(BlockState s, BlockGetter g, BlockPos p, CollisionContext c) {
        return SHAPE;
    }
}
