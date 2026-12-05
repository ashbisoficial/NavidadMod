package com.ashbis.navidadmod.client;

import com.ashbis.navidadmod.NavidadMod;
import com.ashbis.navidadmod.registry.ModBlockEntities;
import com.ashbis.navidadmod.registry.ModBlocks;
import com.ashbis.navidadmod.registry.ModItems;
import com.ashbis.navidadmod.block.TintBlockEntity;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.world.item.Item;
import net.minecraft.world.level.FoliageColor;
import net.minecraft.world.level.block.Block;
import net.minecraftforge.registries.RegistryObject;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.client.event.EntityRenderersEvent;
import net.minecraftforge.client.event.RegisterColorHandlersEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;

@Mod.EventBusSubscriber(modid = NavidadMod.MODID, bus = Mod.EventBusSubscriber.Bus.MOD, value = Dist.CLIENT)
public final class ClientSetup {
    private ClientSetup() {
    }

    @SubscribeEvent
    public static void registerRenderers(EntityRenderersEvent.RegisterRenderers event) {
        event.registerBlockEntityRenderer(ModBlockEntities.TREE.get(), TreeRenderer::new);
    }

    /** Las hojas del arbol usan la textura del abeto vanilla, con su mismo tinte verde. */
    @SubscribeEvent
    public static void blockColors(RegisterColorHandlersEvent.Block event) {
        event.register((state, level, pos, tint) -> FoliageColor.getEvergreenColor(), ModBlocks.TREE.get());
        Block[] tinted = ModBlocks.TINT_BLOCKS.stream().map(RegistryObject::get).toArray(Block[]::new);
        event.register((state, level, pos, tint) ->
                level != null && pos != null && level.getBlockEntity(pos) instanceof TintBlockEntity t ? t.getColor() : 0xFFFFFF,
                tinted);
    }

    @SubscribeEvent
    public static void itemColors(RegisterColorHandlersEvent.Item event) {
        event.register((stack, tint) -> FoliageColor.getEvergreenColor(), ModItems.TREE.get());
        Item[] items = ModBlocks.TINT_BLOCKS.stream().map(b -> b.get().asItem()).toArray(Item[]::new);
        event.register((stack, tint) -> {
            CompoundTag tag = stack.getTagElement("BlockEntityTag");
            return tag != null && tag.contains("Color") ? tag.getInt("Color") : 0xFFFFFF;
        }, items);
    }
}
