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
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.RenderShape;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.BooleanProperty;
import net.minecraft.world.level.block.state.properties.IntegerProperty;
import net.minecraft.world.level.material.PushReaction;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.Vec3;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.world.phys.shapes.VoxelShape;

/**
 * Arbol de navidad multibloque de 3 tamaños (3x3x4, 5x5x7 y 7x7x10). Cada celda que toca el follaje es este mismo
 * bloque con LAYER (altura), DX y DZ (posicion). Cada celda dibuja su parte del arbol y guarda los adornos colgados
 * en ella. Las celdas vacias (esquinas de arriba) no existen.
 */
public class ChristmasTreeBlock extends BaseEntityBlock {
    public static final IntegerProperty LAYER = IntegerProperty.create("layer", 0, 9);
    public static final IntegerProperty DX = IntegerProperty.create("dx", 0, 6);
    public static final IntegerProperty DZ = IntegerProperty.create("dz", 0, 6);
    /** true cuando la celda tiene adornos colgados: entonces emite luz. */
    public static final BooleanProperty LIT = BooleanProperty.create("lit");

    private static boolean suppressItemDrop = false;

    private final int w;
    private final int h;
    private final int c;
    private final VoxelShape[][][] shapes;

    public ChristmasTreeBlock(Properties props, int size) {
        super(props);
        this.w = Content.TREE_W[size];
        this.h = Content.TREE_H[size];
        this.c = w / 2;
        this.shapes = new VoxelShape[h][w][w];
        int[][] tiers = Content.TREE_TIERS[size];
        int[] trunk = Content.TREE_TRUNK[size];
        for (int l = 0; l < h; l++) {
            for (int dx = 0; dx < w; dx++) {
                for (int dz = 0; dz < w; dz++) {
                    int ox = dx - c;
                    int oz = dz - c;
                    VoxelShape s = Shapes.empty();
                    for (int i = 0; i <= tiers.length; i++) {
                        int[] t = i < tiers.length ? tiers[i] : new int[]{0, trunk[0], trunk[1]};
                        int lo = Math.max(t[0], 16 * l);
                        int hi = Math.min(t[1], 16 * l + 16);
                        if (lo >= hi) {
                            continue;
                        }
                        double x0 = Math.max(0, 8 - t[2] - 16 * ox);
                        double x1 = Math.min(16, 8 + t[2] - 16 * ox);
                        double z0 = Math.max(0, 8 - t[2] - 16 * oz);
                        double z1 = Math.min(16, 8 + t[2] - 16 * oz);
                        if (x0 < x1 && z0 < z1) {
                            s = Shapes.or(s, Shapes.box(x0 / 16, (lo - 16 * l) / 16.0, z0 / 16, x1 / 16,
                                    (hi - 16 * l) / 16.0, z1 / 16));
                        }
                    }
                    shapes[l][dx][dz] = s;
                }
            }
        }
        registerDefaultState(stateDefinition.any().setValue(LAYER, 0).setValue(DX, c).setValue(DZ, c).setValue(LIT, false));
    }

    public int treeWidth() {
        return w;
    }

    public int treeHeight() {
        return h;
    }

    public int center() {
        return c;
    }

    public boolean hasCell(int l, int dx, int dz) {
        return !shapes[l][dx][dz].isEmpty();
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
        builder.add(LAYER, DX, DZ, LIT);
    }

    public BlockPos originOf(BlockPos pos, BlockState s) {
        return pos.offset(c - s.getValue(DX), -s.getValue(LAYER), c - s.getValue(DZ));
    }

    @Override
    public VoxelShape getShape(BlockState s, BlockGetter g, BlockPos p, CollisionContext ctx) {
        int l = s.getValue(LAYER);
        int dx = s.getValue(DX);
        int dz = s.getValue(DZ);
        if (l >= h || dx >= w || dz >= w) {
            return Shapes.empty();
        }
        return shapes[l][dx][dz];
    }

    @Override
    public RenderShape getRenderShape(BlockState s) {
        return RenderShape.MODEL;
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
            BlockPos top = originOf(pos, state).above(h);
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
        if (!level.isClientSide) {
            if (!player.isCreative()) {
                Block.popResource(level, pos, new ItemStack(this.asItem()));
            }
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
                Block.popResource(level, pos, new ItemStack(this.asItem()));
            }
            removeAll(level, pos, state);
        }
        super.onRemove(state, level, pos, newState, moving);
    }

    /** True si las demas celdas siguen presentes (primera en romperse, p.ej. por una explosion). */
    private boolean isIntact(Level level, BlockPos pos, BlockState state) {
        BlockPos o = originOf(pos, state);
        for (int l = 0; l < h; l++) {
            for (int dx = 0; dx < w; dx++) {
                for (int dz = 0; dz < w; dz++) {
                    if (!hasCell(l, dx, dz)) {
                        continue;
                    }
                    BlockPos p = o.offset(dx - c, l, dz - c);
                    if (!p.equals(pos) && !level.getBlockState(p).is(this)) {
                        return false;
                    }
                }
            }
        }
        return true;
    }

    private void removeAll(Level level, BlockPos pos, BlockState state) {
        BlockPos o = originOf(pos, state);
        for (int l = 0; l < h; l++) {
            for (int dx = 0; dx < w; dx++) {
                for (int dz = 0; dz < w; dz++) {
                    if (!hasCell(l, dx, dz)) {
                        continue;
                    }
                    BlockPos p = o.offset(dx - c, l, dz - c);
                    if (!p.equals(pos) && level.getBlockState(p).is(this)) {
                        level.setBlock(p, Blocks.AIR.defaultBlockState(), Block.UPDATE_ALL);
                    }
                }
            }
        }
    }
}
