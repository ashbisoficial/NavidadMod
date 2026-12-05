package com.ashbis.navidadmod.block;

import com.ashbis.navidadmod.NavidadMod;
import java.util.List;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.RandomSource;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.BaseEntityBlock;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.HorizontalDirectionalBlock;
import net.minecraft.world.level.block.RenderShape;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.BooleanProperty;
import net.minecraft.world.level.block.state.properties.DirectionProperty;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.VoxelShape;

/** Regalo "blind box": se abre con click derecho y suelta un premio sorpresa. */
public class GiftBlock extends BaseEntityBlock {
    public static final DirectionProperty FACING = HorizontalDirectionalBlock.FACING;
    public static final BooleanProperty OPENING = BooleanProperty.create("opening");
    private static final VoxelShape SHAPE = Block.box(1, 0, 1, 15, 14, 15);
    private static final int OPEN_TICKS = 22;

    private final String tier;

    public GiftBlock(Properties props, String tier) {
        super(props);
        this.tier = tier;
        registerDefaultState(stateDefinition.any().setValue(FACING, net.minecraft.core.Direction.NORTH).setValue(OPENING, false));
    }

    public ResourceLocation defaultTable() {
        return new ResourceLocation(NavidadMod.MODID, "gifts/" + tier);
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
        builder.add(FACING, OPENING);
    }

    @Override
    public BlockState getStateForPlacement(BlockPlaceContext ctx) {
        return defaultBlockState().setValue(FACING, ctx.getHorizontalDirection().getOpposite());
    }

    @Override
    public VoxelShape getShape(BlockState s, BlockGetter g, BlockPos p, CollisionContext c) {
        return SHAPE;
    }

    @Override
    public RenderShape getRenderShape(BlockState state) {
        return RenderShape.MODEL;
    }

    @Override
    public BlockEntity newBlockEntity(BlockPos pos, BlockState state) {
        return new GiftBlockEntity(pos, state);
    }

    @Override
    public InteractionResult use(BlockState state, Level level, BlockPos pos, Player player,
                                 InteractionHand hand, BlockHitResult hit) {
        if (hand != InteractionHand.MAIN_HAND) {
            return InteractionResult.PASS;
        }
        // Staff: agachado + mano vacia -> editar el contenido
        if (player.isShiftKeyDown() && player.getMainHandItem().isEmpty() && player.hasPermissions(2)) {
            if (!level.isClientSide && level.getBlockEntity(pos) instanceof GiftBlockEntity be) {
                player.openMenu(be);
            }
            return InteractionResult.sidedSuccess(level.isClientSide);
        }
        if (state.getValue(OPENING)) {
            return InteractionResult.CONSUME;
        }
        if (!level.isClientSide) {
            if (level.getBlockEntity(pos) instanceof GiftBlockEntity be) {
                be.setOpener(player.getUUID());
            }
            level.setBlock(pos, state.setValue(OPENING, true), Block.UPDATE_ALL);
            level.scheduleTick(pos, this, OPEN_TICKS);
            level.playSound(null, pos, SoundEvents.WOOL_BREAK, SoundSource.BLOCKS, 1.2F, 1.0F);
            level.playSound(null, pos, SoundEvents.NOTE_BLOCK_CHIME.get(), SoundSource.BLOCKS, 1.0F, 1.5F);
        }
        return InteractionResult.sidedSuccess(level.isClientSide);
    }

    @Override
    public void tick(BlockState state, ServerLevel level, BlockPos pos, RandomSource random) {
        if (!state.getValue(OPENING) || !(level.getBlockEntity(pos) instanceof GiftBlockEntity be)) {
            return;
        }
        ServerPlayer player = be.getOpener() == null ? null : level.getServer().getPlayerList().getPlayer(be.getOpener());
        List<ItemStack> prizes = be.roll(player, defaultTable());
        double x = pos.getX() + 0.5, y = pos.getY() + 0.8, z = pos.getZ() + 0.5;
        for (ItemStack s : prizes) {
            ItemEntity e = new ItemEntity(level, x, y, z, s);
            e.setDeltaMovement((random.nextDouble() - 0.5) * 0.25, 0.38, (random.nextDouble() - 0.5) * 0.25);
            e.setDefaultPickUpDelay();
            level.addFreshEntity(e);
            if (player != null) {
                player.sendSystemMessage(Component.translatable("message.navidadmod.gift_opened",
                        Component.literal(s.getCount() + "x ").append(s.getHoverName())));
            }
        }
        level.sendParticles(ParticleTypes.FIREWORK, x, y, z, 40, 0.3, 0.3, 0.3, 0.15);
        level.sendParticles(ParticleTypes.HAPPY_VILLAGER, x, y, z, 12, 0.4, 0.4, 0.4, 0.0);
        level.sendParticles(ParticleTypes.END_ROD, x, y, z, 15, 0.3, 0.3, 0.3, 0.1);
        level.playSound(null, pos, SoundEvents.FIREWORK_ROCKET_BLAST, SoundSource.BLOCKS, 1.0F, 1.0F);
        level.playSound(null, pos, SoundEvents.PLAYER_LEVELUP, SoundSource.BLOCKS, 0.7F, 1.4F);
        level.removeBlock(pos, false);
    }
}
