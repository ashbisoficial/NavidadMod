package com.ashbis.navidadmod.registry;

import com.ashbis.navidadmod.Content;
import com.ashbis.navidadmod.NavidadMod;
import com.ashbis.navidadmod.item.ChristmasTreeItem;
import com.ashbis.navidadmod.item.OrnamentItem;
import com.ashbis.navidadmod.item.WreathItem;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.Item;
import net.minecraftforge.registries.DeferredRegister;
import net.minecraftforge.registries.ForgeRegistries;
import net.minecraftforge.registries.RegistryObject;

public final class ModItems {
    public static final DeferredRegister<Item> ITEMS = DeferredRegister.create(ForgeRegistries.ITEMS, NavidadMod.MODID);

    public static final RegistryObject<Item> TREE = ITEMS.register("christmas_tree",
            () -> new ChristmasTreeItem(ModBlocks.TREE.get(), new Item.Properties()));
    public static final RegistryObject<Item> STAR = ITEMS.register("christmas_star",
            () -> new BlockItem(ModBlocks.STAR.get(), new Item.Properties()));

    public static RegistryObject<Item> WREATH;

    static {
        for (String name : Content.ORNAMENTS) {
            ITEMS.register("ornament_" + name, () -> new OrnamentItem(new Item.Properties()));
        }
        ModBlocks.DECOS.forEach((name, block) -> {
            if (name.equals("wreath")) {
                WREATH = ITEMS.register(name, () -> new WreathItem(block.get(), new Item.Properties()));
            } else {
                ITEMS.register(name, () -> new BlockItem(block.get(), new Item.Properties()));
            }
        });
        ModBlocks.GIFTS.forEach((tier, block) ->
                ITEMS.register("gift_" + tier, () -> new BlockItem(block.get(), new Item.Properties().stacksTo(16))));
    }

    private ModItems() {
    }
}
