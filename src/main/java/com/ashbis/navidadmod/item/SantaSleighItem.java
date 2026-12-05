package com.ashbis.navidadmod.item;

import com.ashbis.navidadmod.entity.SantaSleighEntity;
import com.ashbis.navidadmod.registry.ModEntities;
import net.minecraft.network.chat.Component;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.context.UseOnContext;
import net.minecraft.world.level.Level;

/** Invoca el trineo volador. Solo el staff (permiso nivel 2). */
public class SantaSleighItem extends Item {
    public SantaSleighItem(Properties properties) {
        super(properties.stacksTo(1));
    }

    @Override
    public InteractionResult useOn(UseOnContext ctx) {
        Level level = ctx.getLevel();
        Player player = ctx.getPlayer();
        if (player == null || !player.hasPermissions(2)) {
            if (player != null && !level.isClientSide) {
                player.displayClientMessage(Component.translatable("message.navidadmod.staff_only"), true);
            }
            return InteractionResult.sidedSuccess(level.isClientSide);
        }
        if (!level.isClientSide) {
            SantaSleighEntity e = ModEntities.SANTA_SLEIGH.get().create(level);
            if (e != null) {
                var p = ctx.getClickedPos().relative(ctx.getClickedFace());
                e.moveTo(p.getX() + 0.5, p.getY() + 0.1, p.getZ() + 0.5, player.getYRot(), 0);
                level.addFreshEntity(e);
                if (!player.getAbilities().instabuild) {
                    ctx.getItemInHand().shrink(1);
                }
            }
        }
        return InteractionResult.sidedSuccess(level.isClientSide);
    }
}
