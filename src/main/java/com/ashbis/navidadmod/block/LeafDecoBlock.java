package com.ashbis.navidadmod.block;

import com.ashbis.navidadmod.item.OrnamentItem;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.LevelAccessor;
import net.minecraft.world.level.block.PipeBlock;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.network.chat.Component;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.BaseEntityBlock;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.RenderShape;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.Vec3;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.VoxelShape;

/** Bloque de hojas (un poco mas delgado que un cubo) al que se le cuelgan adornos, luces y guirnaldas como al arbol. */
public class LeafDecoBlock extends BaseEntityBlock {
    private static final VoxelShape POST = Block.box(2, 2, 2, 14, 14, 14);
    private static final Direction[] DIRS = Direction.values();
    private final VoxelShape[] shapes = new VoxelShape[64];

    public LeafDecoBlock(Properties props) {
        super(props);
        BlockState def = stateDefinition.any().setValue(ChristmasTreeBlock.LIT, false);
        for (Direction d : DIRS) {
            def = def.setValue(PipeBlock.PROPERTY_BY_DIRECTION.get(d), false);
        }
        registerDefaultState(def);
        for (int i = 0; i < 64; i++) {
            VoxelShape sh = POST;
            for (int k = 0; k < 6; k++) {
                if ((i & (1 << k)) != 0) {
                    sh = Shapes.or(sh, armShape(DIRS[k]));
                }
            }
            shapes[i] = sh;
        }
    }

    private static VoxelShape armShape(Direction d) {
        return switch (d) {
            case NORTH -> Block.box(2, 2, 0, 14, 14, 2);
            case SOUTH -> Block.box(2, 2, 14, 14, 14, 16);
            case WEST -> Block.box(0, 2, 2, 2, 14, 14);
            case EAST -> Block.box(14, 2, 2, 16, 14, 14);
            case UP -> Block.box(2, 14, 2, 14, 16, 14);
            default -> Block.box(2, 0, 2, 14, 2, 14);
        };
    }

    private static boolean connects(BlockState neighbor) {
        return neighbor.getBlock() instanceof LeafDecoBlock;
    }

    @Override
    public BlockState getStateForPlacement(BlockPlaceContext ctx) {
        BlockState st = defaultBlockState();
        for (Direction d : DIRS) {
            st = st.setValue(PipeBlock.PROPERTY_BY_DIRECTION.get(d), connects(ctx.getLevel().getBlockState(ctx.getClickedPos().relative(d))));
        }
        return st;
    }

    @Override
    public BlockState updateShape(BlockState state, Direction dir, BlockState neighbor, LevelAccessor level, BlockPos pos, BlockPos nPos) {
        return state.setValue(PipeBlock.PROPERTY_BY_DIRECTION.get(dir), connects(neighbor));
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
        builder.add(ChristmasTreeBlock.LIT, PipeBlock.NORTH, PipeBlock.EAST, PipeBlock.SOUTH, PipeBlock.WEST, PipeBlock.UP, PipeBlock.DOWN);
    }

    @Override
    public VoxelShape getShape(BlockState s, BlockGetter g, BlockPos p, CollisionContext c) {
        int i = 0;
        for (int k = 0; k < 6; k++) {
            if (s.getValue(PipeBlock.PROPERTY_BY_DIRECTION.get(DIRS[k]))) {
                i |= 1 << k;
            }
        }
        return shapes[i];
    }

    @Override
    public RenderShape getRenderShape(BlockState s) {
        return RenderShape.MODEL;
    }

    @Override
    public BlockEntity newBlockEntity(BlockPos pos, BlockState state) {
        return new TreeBlockEntity(pos, state);
    }

    @Override
    public InteractionResult use(BlockState state, Level level, BlockPos pos, Player player,
                                 InteractionHand hand, BlockHitResult hit) {
        ItemStack held = player.getItemInHand(hand);
        if (!(level.getBlockEntity(pos) instanceof TreeBlockEntity be)) {
            return InteractionResult.PASS;
        }
        if (held.getItem() instanceof OrnamentItem) {
            if (!level.isClientSide) {
                Vec3 local = hit.getLocation().subtract(pos.getX(), pos.getY(), pos.getZ());
                Vec3 off = Vec3.atLowerCornerOf(hit.getDirection().getNormal()).scale(0.06);
                ItemStack one = held.copy();
                one.setCount(1);
                if (be.add(one, local.add(off), hit.getDirection())) {
                    level.playSound(null, pos, SoundEvents.AMETHYST_BLOCK_PLACE, SoundSource.BLOCKS, 0.8F, 1.4F);
                    if (!player.getAbilities().instabuild) {
                        held.shrink(1);
                    }
                } else {
                    player.displayClientMessage(Component.translatable("message.navidadmod.tree_full"), true);
                }
            }
            return InteractionResult.sidedSuccess(level.isClientSide);
        }
        if (held.isEmpty() && hand == InteractionHand.MAIN_HAND) {
            Vec3 local = hit.getLocation().subtract(pos.getX(), pos.getY(), pos.getZ());
            double reach = player.isShiftKeyDown() ? 0.6 : 0.25;
            if (be.hasNear(local, reach)) {
                if (!level.isClientSide) {
                    ChristmasTreeBlock.giveBack(level, pos, player, be.removeNearest(local, reach));
                }
                return InteractionResult.sidedSuccess(level.isClientSide);
            }
        }
        return InteractionResult.PASS;
    }

    @Override
    public void onRemove(BlockState state, Level level, BlockPos pos, BlockState newState, boolean moving) {
        if (!state.is(newState.getBlock()) && !level.isClientSide && level.getBlockEntity(pos) instanceof TreeBlockEntity t) {
            t.dropAll(level, pos);
        }
        super.onRemove(state, level, pos, newState, moving);
    }
}
