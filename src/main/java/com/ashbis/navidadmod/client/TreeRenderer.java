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
import net.minecraftforge.registries.ForgeRegistries;

/** Dibuja los adornos que el jugador colgo en cada celda del arbol. */
public class TreeRenderer implements BlockEntityRenderer<TreeBlockEntity> {
    private static final java.util.Map<net.minecraft.world.item.Item, Boolean> LIGHTS =
            new java.util.concurrent.ConcurrentHashMap<>();
    private final ItemRenderer itemRenderer;

    public TreeRenderer(BlockEntityRendererProvider.Context ctx) {
        this.itemRenderer = ctx.getItemRenderer();
    }

    @Override
    public int getViewDistance() {
        return 40;
    }

    @Override
    public void render(TreeBlockEntity be, float partialTick, PoseStack ps, MultiBufferSource buffer,
                       int light, int overlay) {
        Level level = be.getLevel();
        if (level == null || be.getOrnaments().isEmpty()) {
            return;
        }
        float t = level.getGameTime() + partialTick;
        for (TreeBlockEntity.Ornament o : be.getOrnaments()) {
            // parpadeo: cada adorno tiene su propia fase; las luces alternan fuerte, el resto titila suave
            float phase = ((Float.floatToIntBits(o.x() * 31.0F + o.y() * 17.0F + o.z() * 13.0F) & 1023) / 1023.0F);
            boolean lights = LIGHTS.computeIfAbsent(o.stack().getItem(), it -> {
                var key = ForgeRegistries.ITEMS.getKey(it);
                return key != null && key.getPath().startsWith("ornament_lights");
            });
            int bulb = LightTexture.FULL_BRIGHT;
            if (lights) {
                if (((int) ((t + phase * 20.0F) / 8.0F)) % 2 == 1) {
                    bulb = LightTexture.pack(3, 3);
                }
            } else if ((t + phase * 60.0F) % 60.0F < 7.0F) {
                bulb = LightTexture.pack(9, 9);
            }
            Direction d = Direction.from3DDataValue(o.dir());
            ps.pushPose();
            ps.translate(o.x(), o.y(), o.z());
            ps.mulPose(Axis.XP.rotationDegrees(d.getStepY() * -90.0F));
            ps.mulPose(Axis.YP.rotationDegrees(180.0F - d.toYRot()));
            ps.scale(0.6F, 0.6F, 0.6F);
            itemRenderer.renderStatic(o.stack(), ItemDisplayContext.FIXED, bulb, overlay, ps, buffer, level, 0);
            ps.popPose();
        }
    }
}
