package com.ashbis.navidadmod.block;

import com.ashbis.navidadmod.Content;
import com.ashbis.navidadmod.item.OrnamentItem;
import com.ashbis.navidadmod.registry.ModBlocks;
import com.ashbis.navidadmod.registry.ModItems;
import net.minecraft.core.BlockPos;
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
import net.minecraft.world.level.block.state.properties.IntegerProperty;
import net.minecraft.world.level.material.PushReaction;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.Vec3;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.world.phys.shapes.VoxelShape;

/**
 * Arbol de navidad multibloque: 3x3 de base x 4 de alto. Cada celda es este mismo bloque con
 * las propiedades LAYER (0-3, altura), DX y DZ (0-2, posicion). La celda central (dx=1, dz=1)
 * dibuja el modelo; las demas son invisibles. Cada celda guarda los adornos que se cuelgan en ella.
 */
public class ChristmasTreeBlock extends BaseEntityBlock {
    public static final IntegerProperty LAYER = IntegerProperty.create("layer", 0, 3);
    public static final IntegerProperty DX = IntegerProperty.create("dx", 0, 2);
    public static final IntegerProperty DZ = IntegerProperty.create("dz", 0, 2);

    private static final VoxelShape[][][] SHAPES = new VoxelShape[4][3][3];
    private static boolean suppressItemDrop = false;

    static {
        for (int l = 0; l < 4; l++) {
            for (int dx = 0; dx < 3; dx++) {
                for (int dz = 0; dz < 3; dz++) {
                    VoxelShape s = Shapes.empty();
                    for (int[] t : Content.TIERS[l]) {
                        double x0 = Math.max(0, 8 - t[2] - 16 * (dx - 1));
                        double x1 = Math.min(16, 8 + t[2] - 16 * (dx - 1));
                        double z0 = Math.max(0, 8 - t[2] - 16 * (dz - 1));
                        double z1 = Math.min(16, 8 + t[2] - 16 * (dz - 1));
                        if (x0 < x1 && z0 < z1) {
                            s = Shapes.or(s, Shapes.box(x0 / 16, t[0] / 16.0, z0 / 16, x1 / 16, t[1] / 16.0, z1 / 16));
                        }
                    }
                    SHAPES[l][dx][dz] = s;
                }
            }
        }
    }

    public ChristmasTreeBlock(Properties props) {
        super(props);
        registerDefaultState(stateDefinition.any().setValue(LAYER, 0).setValue(DX, 1).setValue(DZ, 1));
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
        builder.add(LAYER, DX, DZ);
    }

    public static BlockPos originOf(BlockPos pos, BlockState s) {
        return pos.offset(1 - s.getValue(DX), -s.getValue(LAYER), 1 - s.getValue(DZ));
    }

    @Override
    public VoxelShape getShape(BlockState s, BlockGetter g, BlockPos p, CollisionContext c) {
        return SHAPES[s.getValue(LAYER)][s.getValue(DX)][s.getValue(DZ)];
    }

    @Override
    public RenderShape getRenderShape(BlockState s) {
        return (s.getValue(DX) == 1 && s.getValue(DZ) == 1) ? RenderShape.MODEL : RenderShape.INVISIBLE;
    }

    @Override
    public PushReaction getPistonPushReaction(BlockState state) {
        return PushReaction.BLOCK;
    }

    @Override
    public BlockEntity newBlockEntity(BlockPos pos, BlockState state) {
        return new TreeBlockEntity(pos, state);
    }

    @Override
    public InteractionResult use(BlockState state, Level level, BlockPos pos, Player player,
                                 InteractionHand hand, BlockHitResult hit) {
        ItemStack held = player.getItemInHand(hand);

        // Estrella en la punta
        if (held.is(ModItems.STAR.get())) {
            BlockPos top = originOf(pos, state).above(4);
            if (!level.getBlockState(top).canBeReplaced()) {
                if (!level.isClientSide) {
                    player.displayClientMessage(Component.translatable("message.navidadmod.tree_star_full"), true);
                }
                return InteractionResult.sidedSuccess(level.isClientSide);
            }
            if (!level.isClientSide) {
                level.setBlock(top, ModBlocks.STAR.get().defaultBlockState(), Block.UPDATE_ALL);
                level.playSound(null, top, SoundEvents.AMETHYST_BLOCK_CHIME, SoundSource.BLOCKS, 1.0F, 1.2F);
                if (!player.getAbilities().instabuild) {
                    held.shrink(1);
                }
            }
            return InteractionResult.sidedSuccess(level.isClientSide);
        }

        // Colgar adorno donde se hace click
        if (held.getItem() instanceof OrnamentItem) {
            if (!(level.getBlockEntity(pos) instanceof TreeBlockEntity tree)) {
                return InteractionResult.PASS;
            }
            if (!level.isClientSide) {
                Vec3 local = hit.getLocation().subtract(pos.getX(), pos.getY(), pos.getZ());
                Vec3 off = Vec3.atLowerCornerOf(hit.getDirection().getNormal()).scale(0.06);
                ItemStack one = held.copy();
                one.setCount(1);
                if (tree.add(one, local.add(off), hit.getDirection())) {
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

        // Mano vacia: click derecho sobre un adorno lo quita (agachado: con mas tolerancia)
        if (held.isEmpty() && hand == InteractionHand.MAIN_HAND
                && level.getBlockEntity(pos) instanceof TreeBlockEntity tree) {
            Vec3 local = hit.getLocation().subtract(pos.getX(), pos.getY(), pos.getZ());
            double reach = player.isShiftKeyDown() ? 0.6 : 0.25;
            if (tree.hasNear(local, reach)) {
                if (!level.isClientSide) {
                    giveBack(level, pos, player, tree.removeNearest(local, reach));
                }
                return InteractionResult.sidedSuccess(level.isClientSide);
            }
        }
        return InteractionResult.PASS;
    }

    public static void giveBack(Level level, BlockPos pos, Player player, ItemStack got) {
        if (got.isEmpty()) {
            return;
        }
        level.playSound(null, pos, SoundEvents.AMETHYST_BLOCK_BREAK, SoundSource.BLOCKS, 0.8F, 1.2F);
        if (!player.addItem(got)) {
            player.drop(got, false);
        }
    }

    @Override
    public void playerWillDestroy(Level level, BlockPos pos, BlockState state, Player player) {
        if (!level.isClientSide && !player.isCreative()) {
            Block.popResource(level, pos, new ItemStack(ModItems.TREE.get()));
        }
        if (!level.isClientSide) {
            suppressItemDrop = true;
            try {
                removeAll(level, pos, state);
            } finally {
                suppressItemDrop = false;
            }
        }
        super.playerWillDestroy(level, pos, state, player);
    }

    @Override
    public void onRemove(BlockState state, Level level, BlockPos pos, BlockState newState, boolean moving) {
        if (!state.is(newState.getBlock()) && !level.isClientSide) {
            if (level.getBlockEntity(pos) instanceof TreeBlockEntity t) {
                t.dropAll(level, pos);
            }
            if (!suppressItemDrop && isIntact(level, pos, state)) {
                Block.popResource(level, pos, new ItemStack(ModItems.TREE.get()));
            }
            removeAll(level, pos, state);
        }
        super.onRemove(state, level, pos, newState, moving);
    }

    /** True si las otras 35 celdas siguen presentes (primera celda en romperse, p.ej. por una explosion). */
    private static boolean isIntact(Level level, BlockPos pos, BlockState state) {
        BlockPos o = originOf(pos, state);
        for (int l = 0; l < 4; l++) {
            for (int dx = 0; dx < 3; dx++) {
                for (int dz = 0; dz < 3; dz++) {
                    BlockPos p = o.offset(dx - 1, l, dz - 1);
                    if (!p.equals(pos) && !level.getBlockState(p).is(ModBlocks.TREE.get())) {
                        return false;
                    }
                }
            }
        }
        return true;
    }

    private static void removeAll(Level level, BlockPos pos, BlockState state) {
        BlockPos o = originOf(pos, state);
        for (int l = 0; l < 4; l++) {
            for (int dx = 0; dx < 3; dx++) {
                for (int dz = 0; dz < 3; dz++) {
                    BlockPos p = o.offset(dx - 1, l, dz - 1);
                    if (!p.equals(pos) && level.getBlockState(p).is(ModBlocks.TREE.get())) {
                        level.setBlock(p, net.minecraft.world.level.block.Blocks.AIR.defaultBlockState(), Block.UPDATE_ALL);
                    }
                }
            }
        }
    }
}
