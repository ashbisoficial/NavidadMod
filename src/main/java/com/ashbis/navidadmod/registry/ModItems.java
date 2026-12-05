package com.ashbis.navidadmod.registry;

import com.ashbis.navidadmod.Content;
import com.ashbis.navidadmod.NavidadMod;
import com.ashbis.navidadmod.item.ChristmasTreeItem;
import com.ashbis.navidadmod.item.OrnamentItem;
import com.ashbis.navidadmod.item.SantaSleighItem;
import com.ashbis.navidadmod.item.TallItem;
import com.ashbis.navidadmod.item.WreathItem;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.Item;
import net.minecraftforge.registries.DeferredRegister;
import net.minecraftforge.registries.ForgeRegistries;
import net.minecraftforge.registries.RegistryObject;

public final class ModItems {
    public static final DeferredRegister<Item> ITEMS = DeferredRegister.create(ForgeRegistries.ITEMS, NavidadMod.MODID);

    public static RegistryObject<Item> TREE;
    public static final RegistryObject<Item> STAR = ITEMS.register("christmas_star",
            () -> new BlockItem(ModBlocks.STAR.get(), new Item.Properties()));

    public static RegistryObject<Item> WREATH;
    public static final RegistryObject<Item> SANTA_SLEIGH = ITEMS.register("santa_sleigh",
            () -> new SantaSleighItem(new Item.Properties()));

    static {
        ModBlocks.TREES.forEach((name, block) -> {
            RegistryObject<Item> ro = ITEMS.register(name, () -> new ChristmasTreeItem(block.get(), new Item.Properties()));
            if (name.equals("christmas_tree")) {
                TREE = ro;
            }
        });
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
        ModBlocks.TALLS.forEach((name, block) -> ITEMS.register(name, () -> new TallItem(block.get(), new Item.Properties())));
        ModBlocks.GIFTS.forEach((tier, block) ->
                ITEMS.register("gift_" + tier, () -> new BlockItem(block.get(), new Item.Properties().stacksTo(16))));
    }

    private ModItems() {
    }
}
