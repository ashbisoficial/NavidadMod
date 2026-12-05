package com.ashbis.navidadmod.item;

import com.ashbis.navidadmod.client.HatModels;
import java.util.function.Consumer;
import net.minecraft.client.model.HumanoidModel;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.item.ArmorItem;
import net.minecraft.world.item.ItemStack;
import net.minecraftforge.client.extensions.common.IClientItemExtensions;

/** Gorro/cuernos: se equipa en la cabeza (click derecho o arrastrando al slot) y se ve en 3D. */
public class HatItem extends ArmorItem {
    private final String kind;

    public HatItem(String kind, Properties properties) {
        super(HatMaterial.INSTANCE, ArmorItem.Type.HELMET, properties);
        this.kind = kind;
    }

    @Override
    public String getArmorTexture(ItemStack stack, Entity entity, EquipmentSlot slot, String type) {
        return "navidadmod:textures/models/armor/hats.png";
    }

    @Override
    public void initializeClient(Consumer<IClientItemExtensions> consumer) {
        consumer.accept(new IClientItemExtensions() {
            @Override
            public HumanoidModel<?> getHumanoidArmorModel(LivingEntity entity, ItemStack stack, EquipmentSlot slot,
                                                          HumanoidModel<?> original) {
                return HatModels.get(kind, original);
            }
        });
    }
}
