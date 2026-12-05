package com.ashbis.navidadmod.client;

import com.ashbis.navidadmod.NavidadMod;
import java.util.HashMap;
import java.util.Map;
import net.minecraft.client.Minecraft;
import net.minecraft.client.model.HumanoidModel;
import net.minecraft.client.model.geom.ModelLayerLocation;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.model.geom.PartPose;
import net.minecraft.client.model.geom.builders.CubeListBuilder;
import net.minecraft.client.model.geom.builders.LayerDefinition;
import net.minecraft.client.model.geom.builders.MeshDefinition;
import net.minecraft.client.model.geom.builders.PartDefinition;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.entity.LivingEntity;

/**
 * Modelos 3D de los gorros sobre la cabeza. Todos usan la textura hats.png (128x128), dividida en zonas de color
 * solido de 64x16: el indice de color elige la zona.
 */
public final class HatModels {
    // indices de color = HAT_PALETTE del generador
    private static final int RED = 0, WHITE = 1, GREEN = 2, BROWN = 3, GOLD = 4, DARK_GREEN = 6, TAN = 7, SKIN = 8;

    public static final Map<String, ModelLayerLocation> LAYERS = new HashMap<>();
    private static final Map<String, HumanoidModel<LivingEntity>> CACHE = new HashMap<>();

    static {
        for (String k : new String[]{"hat_santa", "hat_elf", "hat_antlers"}) {
            LAYERS.put(k, new ModelLayerLocation(new ResourceLocation(NavidadMod.MODID, k), "main"));
        }
    }

    private HatModels() {
    }

    private static void box(CubeListBuilder b, int color, float x, float y, float z, float w, float h, float d) {
        b.texOffs((color / 8) * 64, (color % 8) * 16).addBox(x, y, z, w, h, d);
    }

    private static void mirror(CubeListBuilder b, int color, float x, float y, float z, float w, float h, float d) {
        box(b, color, x, y, z, w, h, d);
        box(b, color, -x - w, y, z, w, h, d);
    }

    private static LayerDefinition layer(CubeListBuilder head) {
        MeshDefinition md = new MeshDefinition();
        PartDefinition root = md.getRoot();
        root.addOrReplaceChild("head", head, PartPose.ZERO);
        for (String n : new String[]{"hat", "body", "right_arm", "left_arm", "right_leg", "left_leg"}) {
            root.addOrReplaceChild(n, CubeListBuilder.create(), PartPose.ZERO);
        }
        return LayerDefinition.create(md, 128, 128);
    }

    public static LayerDefinition santa() {
        CubeListBuilder b = CubeListBuilder.create();
        box(b, WHITE, -4.6F, -9.2F, -4.6F, 9.2F, 2.4F, 9.2F);
        box(b, RED, -4.2F, -12F, -4.2F, 8.4F, 3F, 8.4F);
        box(b, RED, -3.2F, -14F, -3.4F, 6.4F, 2F, 6.4F);
        box(b, RED, -2.3F, -16F, -2.6F, 4.6F, 2F, 4.6F);
        box(b, RED, -1.6F, -17.4F, -1.4F, 3.2F, 1.8F, 3.2F);
        box(b, RED, -1.2F, -18.4F, 0.2F, 2.4F, 1.6F, 2.4F);
        box(b, WHITE, -1.8F, -19F, 2.2F, 3.6F, 3.6F, 3.6F);
        return layer(b);
    }

    public static LayerDefinition elf() {
        CubeListBuilder b = CubeListBuilder.create();
        box(b, DARK_GREEN, -4.7F, -9F, -4.7F, 9.4F, 1.4F, 9.4F);
        box(b, RED, -4.3F, -10.2F, -4.3F, 8.6F, 1.4F, 8.6F);
        box(b, GREEN, -4.1F, -12.4F, -4.1F, 8.2F, 2.4F, 8.2F);
        box(b, GREEN, -3.2F, -14.8F, -3.2F, 6.4F, 2.6F, 6.4F);
        box(b, GREEN, -2.3F, -17.2F, -2.3F, 4.6F, 2.6F, 4.6F);
        box(b, GREEN, -1.5F, -19.6F, -1.5F, 3F, 2.6F, 3F);
        box(b, GOLD, -1F, -21.4F, -1F, 2F, 2F, 2F);
        mirror(b, SKIN, 4F, -4.8F, -1F, 2.4F, 1.6F, 2F);
        mirror(b, SKIN, 5.4F, -6.2F, -0.6F, 1.2F, 1.6F, 1.2F);
        return layer(b);
    }

    public static LayerDefinition antlers() {
        CubeListBuilder b = CubeListBuilder.create();
        box(b, BROWN, -4.4F, -9F, -4.4F, 8.8F, 1.2F, 8.8F);
        mirror(b, TAN, 2.4F, -15F, -0.7F, 1.6F, 6.2F, 1.4F);
        mirror(b, TAN, 2.4F, -13F, -3.4F, 1.6F, 1.2F, 2.8F);
        mirror(b, TAN, 3.9F, -14.6F, -0.7F, 2.4F, 1.4F, 1.4F);
        mirror(b, TAN, 5F, -16.6F, -0.7F, 1.4F, 2.2F, 1.4F);
        mirror(b, TAN, 2.4F, -17.2F, -0.7F, 1.6F, 2.2F, 1.4F);
        mirror(b, RED, 2.5F, -14F, -4.6F, 1.4F, 1.4F, 1.4F);
        return layer(b);
    }

    public static void registerLayers(net.minecraftforge.client.event.EntityRenderersEvent.RegisterLayerDefinitions e) {
        e.registerLayerDefinition(LAYERS.get("hat_santa"), HatModels::santa);
        e.registerLayerDefinition(LAYERS.get("hat_elf"), HatModels::elf);
        e.registerLayerDefinition(LAYERS.get("hat_antlers"), HatModels::antlers);
    }

    public static HumanoidModel<?> get(String kind, HumanoidModel<?> original) {
        HumanoidModel<LivingEntity> m = CACHE.computeIfAbsent(kind, k -> {
            ModelPart root = Minecraft.getInstance().getEntityModels().bakeLayer(LAYERS.get(k));
            return new HumanoidModel<>(root);
        });
        m.crouching = original.crouching;
        m.young = original.young;
        m.riding = original.riding;
        m.leftArmPose = original.leftArmPose;
        m.rightArmPose = original.rightArmPose;
        return m;
    }
}
