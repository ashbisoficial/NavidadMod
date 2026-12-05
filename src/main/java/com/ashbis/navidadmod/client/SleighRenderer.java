package com.ashbis.navidadmod.client;

import com.ashbis.navidadmod.entity.SantaSleighEntity;
import com.ashbis.navidadmod.registry.ModBlocks;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.entity.ItemRenderer;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.client.renderer.texture.TextureAtlas;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import net.minecraft.world.item.ItemDisplayContext;
import net.minecraft.world.item.ItemStack;

/** Dibuja el trineo, 4 renos y a Santa usando los modelos de los items grandes (sin transformacion de display). */
public class SleighRenderer extends EntityRenderer<SantaSleighEntity> {
    private final ItemRenderer items;
    private final ItemStack sleigh = new ItemStack(ModBlocks.TALLS.get("sleigh_big").get().asItem());
    private final ItemStack reindeer = new ItemStack(ModBlocks.TALLS.get("reindeer_big").get().asItem());
    private final ItemStack santa = new ItemStack(ModBlocks.TALLS.get("santa_big").get().asItem());

    public SleighRenderer(EntityRendererProvider.Context ctx) {
        super(ctx);
        this.items = ctx.getItemRenderer();
        this.shadowRadius = 1.0F;
    }

    @Override
    public ResourceLocation getTextureLocation(SantaSleighEntity e) {
        return TextureAtlas.LOCATION_BLOCKS;
    }

    @Override
    public void render(SantaSleighEntity e, float yaw, float partial, PoseStack ps, MultiBufferSource buf, int light) {
        ps.pushPose();
        ps.mulPose(Axis.YP.rotationDegrees(180.0F - Mth.rotLerp(partial, e.yRotO, e.getYRot())));
        float pitch = Mth.lerp(partial, e.xRotO, e.getXRot());
        ps.mulPose(Axis.XP.rotationDegrees(-pitch));
        float t = e.tickCount + partial;
        ps.translate(0, Mth.sin(t * 0.12F) * 0.05F, 0);

        part(sleigh, 0, 0, 0, 1.0F, e, ps, buf, light);
        if (e.getPassengers().size() < 2) {
            part(santa, 0, 0.3, 0.45, 0.45F, e, ps, buf, light);
        }
        for (int row = 0; row < 2; row++) {
            for (int side = -1; side <= 1; side += 2) {
                double flap = Mth.sin(t * 0.3F + row * 1.3F + side) * 0.1;
                part(reindeer, side * 0.62, 0.15 + flap, -1.9 - row * 1.6, 1.0F, e, ps, buf, light);
            }
        }
        ps.popPose();
        super.render(e, yaw, partial, ps, buf, light);
    }

    private void part(ItemStack stack, double x, double y, double z, float scale, SantaSleighEntity e, PoseStack ps,
                      MultiBufferSource buf, int light) {
        ps.pushPose();
        ps.translate(x, y, z);
        ps.scale(scale, scale, scale);
        ps.translate(0, 0.5, 0);
        items.renderStatic(stack, ItemDisplayContext.NONE, light, OverlayTexture.NO_OVERLAY, ps, buf, e.level(), 0);
        ps.popPose();
    }
}
