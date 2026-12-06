package com.ashbis.navidadmod.registry;

import com.ashbis.navidadmod.Content;
import com.ashbis.navidadmod.NavidadMod;
import com.ashbis.navidadmod.item.ChristmasTreeItem;
import com.ashbis.navidadmod.item.OrnamentItem;
import com.ashbis.navidadmod.item.SantaSleighItem;
import com.ashbis.navidadmod.item.TallItem;
import com.ashbis.navidadmod.item.WreathItem;
import com.ashbis.navidadmod.item.DrinkItem;
import com.ashbis.navidadmod.item.HatItem;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.food.FoodProperties;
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
    /** coronas en orden de variante: normal, nevada, blanca, rosada, celeste, negra */
    public static final java.util.List<RegistryObject<Item>> WREATH_ITEMS = new java.util.ArrayList<>();
    private static final java.util.List<String> WREATH_NAMES = java.util.List.of("wreath", "wreath_snow", "wreath_white", "wreath_pink", "wreath_light_blue", "wreath_black");
    public static final RegistryObject<Item> SANTA_SLEIGH = ITEMS.register("santa_sleigh",
            () -> new SantaSleighItem(new Item.Properties()));

    private static void food(String name, int nutrition, float sat, boolean fast) {
        FoodProperties.Builder b = new FoodProperties.Builder().nutrition(nutrition).saturationMod(sat);
        if (fast) {
            b.fast();
        }
        ITEMS.register(name, () -> new Item(new Item.Properties().food(b.build())));
    }

    static {
        food("pan_de_pascua", 8, 0.8F, false);
        food("pan_de_pascua_slice", 3, 0.6F, true);
        food("galleta_jengibre", 2, 0.4F, true);
        ITEMS.register("cola_de_mono", () -> new DrinkItem(new Item.Properties().stacksTo(16).food(
                new FoodProperties.Builder().nutrition(4).saturationMod(0.4F).alwaysEat()
                        .effect(() -> new MobEffectInstance(MobEffects.REGENERATION, 100, 0), 1.0F)
                        .effect(() -> new MobEffectInstance(MobEffects.MOVEMENT_SPEED, 600, 0), 1.0F).build())));
        for (String hat : new String[]{"hat_santa", "hat_elf", "hat_antlers", "hat_snowman", "hat_snowman_face", "hat_snowman_top", "scarf_snowman"}) {
            ITEMS.register(hat, () -> new HatItem(hat, new Item.Properties()));
        }
        ModBlocks.TREES.forEach((name, block) -> {
            RegistryObject<Item> ro = ITEMS.register(name, () -> new ChristmasTreeItem(block.get(), new Item.Properties()));
            if (name.equals("christmas_tree")) {
                TREE = ro;
            }
        });
        ModBlocks.LEAF_DECOS.forEach((name, block) -> ITEMS.register(name, () -> new BlockItem(block.get(), new Item.Properties())));
        for (String name : Content.ORNAMENTS) {
            ITEMS.register("ornament_" + name, () -> new OrnamentItem(new Item.Properties()));
        }
        ModBlocks.DECOS.forEach((name, block) -> {
            if (WREATH_NAMES.contains(name)) {
                RegistryObject<Item> wr = ITEMS.register(name, () -> new WreathItem(block.get(), new Item.Properties(), WREATH_NAMES.indexOf(name)));
                WREATH_ITEMS.add(wr);
                if (name.equals("wreath")) {
                    WREATH = wr;
                }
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
