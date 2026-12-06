package com.ashbis.navidadmod.client;

import com.ashbis.navidadmod.Content;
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

    /** -1 = verde de abeto vanilla; el resto son colores para el follaje blanco. */
    private static int treeTint(String color) {
        return switch (color) {
            case "white" -> 0xFFFFFF;
            case "pink" -> 0xFFA8D0;
            case "light_blue" -> 0x9ADBFF;
            case "black" -> 0x2B2B30;
            default -> -1;
        };
    }

    /** Pasto, hojas y plantas vanilla usan texturas nevadas: sin tinte de bioma para que se vean blancas. */
    @SubscribeEvent
    public static void snowBlockTints(RegisterColorHandlersEvent.Block event) {
        event.register((state, level, pos, index) -> 0xFFFFFF,
                net.minecraft.world.level.block.Blocks.GRASS_BLOCK, net.minecraft.world.level.block.Blocks.GRASS,
                net.minecraft.world.level.block.Blocks.TALL_GRASS, net.minecraft.world.level.block.Blocks.FERN,
                net.minecraft.world.level.block.Blocks.LARGE_FERN, net.minecraft.world.level.block.Blocks.VINE,
                net.minecraft.world.level.block.Blocks.OAK_LEAVES, net.minecraft.world.level.block.Blocks.JUNGLE_LEAVES,
                net.minecraft.world.level.block.Blocks.ACACIA_LEAVES, net.minecraft.world.level.block.Blocks.DARK_OAK_LEAVES,
                net.minecraft.world.level.block.Blocks.MANGROVE_LEAVES);
    }

    /** Agua con aspecto helado: tinte azul hielo uniforme (el agua sigue siendo agua). */
    @SubscribeEvent
    public static void icyWaterTint(RegisterColorHandlersEvent.Block event) {
        event.register((state, level, pos, index) -> 0xF2F8FF, net.minecraft.world.level.block.Blocks.WATER);
    }

    @SubscribeEvent
    public static void snowItemTints(RegisterColorHandlersEvent.Item event) {
        event.register((stack, index) -> 0xFFFFFF,
                net.minecraft.world.item.Items.GRASS_BLOCK, net.minecraft.world.item.Items.GRASS,
                net.minecraft.world.item.Items.TALL_GRASS, net.minecraft.world.item.Items.FERN,
                net.minecraft.world.item.Items.LARGE_FERN, net.minecraft.world.item.Items.VINE,
                net.minecraft.world.item.Items.OAK_LEAVES, net.minecraft.world.item.Items.JUNGLE_LEAVES,
                net.minecraft.world.item.Items.ACACIA_LEAVES, net.minecraft.world.item.Items.DARK_OAK_LEAVES,
                net.minecraft.world.item.Items.MANGROVE_LEAVES);
    }

    @SubscribeEvent
    public static void registerLayers(EntityRenderersEvent.RegisterLayerDefinitions event) {
        HatModels.registerLayers(event);
    }

    @SubscribeEvent
    public static void registerRenderers(EntityRenderersEvent.RegisterRenderers event) {
        event.registerBlockEntityRenderer(ModBlockEntities.TREE.get(), TreeRenderer::new);
        event.registerEntityRenderer(com.ashbis.navidadmod.registry.ModEntities.SANTA_SLEIGH.get(), SleighRenderer::new);
    }

    /** Las hojas del arbol usan la textura del abeto vanilla, con su mismo tinte verde. */
    @SubscribeEvent
    public static void blockColors(RegisterColorHandlersEvent.Block event) {
        for (int si = 0; si < Content.TREE_SIZES.length; si++) {
            for (String color : Content.TREE_COLORS) {
                int rgb = treeTint(color);
                event.register((state, level, pos, tint) -> rgb < 0 ? FoliageColor.getEvergreenColor() : rgb,
                        ModBlocks.TREES.get(ModBlocks.treeName(si, color)).get());
            }
        }
        Block[] tinted = ModBlocks.TINT_BLOCKS.stream().map(RegistryObject::get).toArray(Block[]::new);
        event.register((state, level, pos, tint) ->
                level != null && pos != null && level.getBlockEntity(pos) instanceof TintBlockEntity t ? t.getColor() : 0xFFFFFF,
                tinted);
    }

    @SubscribeEvent
    public static void itemColors(RegisterColorHandlersEvent.Item event) {
        for (int si = 0; si < Content.TREE_SIZES.length; si++) {
            for (String color : Content.TREE_COLORS) {
                int rgb = treeTint(color);
                event.register((stack, tint) -> rgb < 0 ? FoliageColor.getEvergreenColor() : rgb,
                        ModBlocks.TREES.get(ModBlocks.treeName(si, color)).get().asItem());
            }
        }
        Item[] items = ModBlocks.TINT_BLOCKS.stream().map(b -> b.get().asItem()).toArray(Item[]::new);
        event.register((stack, tint) -> {
            CompoundTag tag = stack.getTagElement("BlockEntityTag");
            return tag != null && tag.contains("Color") ? tag.getInt("Color") : 0xFFFFFF;
        }, items);
    }
}
