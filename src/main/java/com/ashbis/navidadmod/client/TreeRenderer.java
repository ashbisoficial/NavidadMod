package com.ashbis.navidadmod.client;

import com.ashbis.navidadmod.block.TreeBlockEntity;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import net.minecraft.client.renderer.LightTexture;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.blockentity.BlockEntityRenderer;
import net.minecraft.client.renderer.blockentity.BlockEntityRendererProvider;
import net.minecraft.client.renderer.entity.ItemRenderer;
import net.minecraft.core.Direction;
import net.minecraft.world.item.ItemDisplayContext;
import net.minecraft.world.level.Level;

/** Dibuja los adornos que el jugador colgo en cada celda del arbol. */
public class TreeRenderer implements BlockEntityRenderer<TreeBlockEntity> {
    private final ItemRenderer itemRenderer;

    public TreeRenderer(BlockEntityRendererProvider.Context ctx) {
        this.itemRenderer = ctx.getItemRenderer();
    }

    @Override
    public void render(TreeBlockEntity be, float partialTick, PoseStack ps, MultiBufferSource buffer,
                       int light, int overlay) {
        Level level = be.getLevel();
        if (level == null || be.getOrnaments().isEmpty()) {
            return;
        }
        for (TreeBlockEntity.Ornament o : be.getOrnaments()) {
            Direction d = Direction.from3DDataValue(o.dir());
            ps.pushPose();
            ps.translate(o.x(), o.y(), o.z());
            ps.mulPose(Axis.XP.rotationDegrees(d.getStepY() * -90.0F));
            ps.mulPose(Axis.YP.rotationDegrees(180.0F - d.toYRot()));
            ps.scale(0.6F, 0.6F, 0.6F);
            itemRenderer.renderStatic(o.stack(), ItemDisplayContext.FIXED, LightTexture.FULL_BRIGHT, overlay, ps, buffer, level, 0);
            ps.popPose();
        }
    }
}
