package com.ashbis.navidadmod.registry;

import com.ashbis.navidadmod.NavidadMod;
import com.ashbis.navidadmod.entity.SantaSleighEntity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.MobCategory;
import net.minecraftforge.registries.DeferredRegister;
import net.minecraftforge.registries.ForgeRegistries;
import net.minecraftforge.registries.RegistryObject;

public final class ModEntities {
    public static final DeferredRegister<EntityType<?>> ENTITIES =
            DeferredRegister.create(ForgeRegistries.ENTITY_TYPES, NavidadMod.MODID);

    public static final RegistryObject<EntityType<SantaSleighEntity>> SANTA_SLEIGH = ENTITIES.register("santa_sleigh",
            () -> EntityType.Builder.<SantaSleighEntity>of(SantaSleighEntity::new, MobCategory.MISC)
                    .sized(2.4F, 1.2F).clientTrackingRange(10).updateInterval(1).fireImmune()
                    .build("santa_sleigh"));

    private ModEntities() {
    }
}
