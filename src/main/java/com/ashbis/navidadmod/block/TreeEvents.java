package com.ashbis.navidadmod.block;

import net.minecraft.core.BlockPos;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.event.entity.player.PlayerInteractEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;

/** Click izquierdo sobre un adorno: lo quita en vez de romper el arbol. */
@Mod.EventBusSubscriber(modid = com.ashbis.navidadmod.NavidadMod.MODID)
public final class TreeEvents {
    private TreeEvents() {
    }

    @SubscribeEvent
    public static void onLeftClick(PlayerInteractEvent.LeftClickBlock event) {
        Player player = event.getEntity();
        Level level = player.level();
        BlockPos pos = event.getPos();
        if (!(level.getBlockState(pos).getBlock() instanceof ChristmasTreeBlock
                || level.getBlockState(pos).getBlock() instanceof LeafDecoBlock)
                || !(level.getBlockEntity(pos) instanceof TreeBlockEntity tree)) {
            return;
        }
        HitResult hr = player.pick(6.0D, 1.0F, false);
        if (!(hr instanceof BlockHitResult bhr) || !bhr.getBlockPos().equals(pos)) {
            return;
        }
        Vec3 local = bhr.getLocation().subtract(pos.getX(), pos.getY(), pos.getZ());
        if (!tree.hasNear(local, 0.25)) {
            return;
        }
        event.setCanceled(true);
        if (!level.isClientSide) {
            ChristmasTreeBlock.giveBack(level, pos, player, tree.removeNearest(local, 0.25));
        }
    }
}
