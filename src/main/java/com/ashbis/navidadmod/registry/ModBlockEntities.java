package com.ashbis.navidadmod.registry;

import com.ashbis.navidadmod.NavidadMod;
import com.ashbis.navidadmod.block.GiftBlockEntity;
import com.ashbis.navidadmod.block.TintBlockEntity;
import com.ashbis.navidadmod.block.TreeBlockEntity;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.entity.BlockEntityType;
import net.minecraftforge.registries.DeferredRegister;
import net.minecraftforge.registries.ForgeRegistries;
import net.minecraftforge.registries.RegistryObject;

public final class ModBlockEntities {
    public static final DeferredRegister<BlockEntityType<?>> BLOCK_ENTITIES =
            DeferredRegister.create(ForgeRegistries.BLOCK_ENTITY_TYPES, NavidadMod.MODID);

    public static final RegistryObject<BlockEntityType<TreeBlockEntity>> TREE = BLOCK_ENTITIES.register("tree",
            () -> BlockEntityType.Builder.of(TreeBlockEntity::new,
                    java.util.stream.Stream.concat(ModBlocks.TREES.values().stream(), ModBlocks.LEAF_DECOS.values().stream())
                            .map(RegistryObject::get).toArray(Block[]::new)).build(null));

    public static final RegistryObject<BlockEntityType<GiftBlockEntity>> GIFT = BLOCK_ENTITIES.register("gift",
            () -> BlockEntityType.Builder.of(GiftBlockEntity::new,
                    ModBlocks.GIFTS.values().stream().map(RegistryObject::get).toArray(Block[]::new)).build(null));

    public static final RegistryObject<BlockEntityType<TintBlockEntity>> TINT = BLOCK_ENTITIES.register("tint",
            () -> BlockEntityType.Builder.of(TintBlockEntity::new,
                    ModBlocks.TINT_BLOCKS.stream().map(RegistryObject::get).toArray(Block[]::new)).build(null));

    private ModBlockEntities() {
    }
}
