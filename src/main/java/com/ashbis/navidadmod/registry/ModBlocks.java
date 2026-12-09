package com.ashbis.navidadmod.registry;

import com.ashbis.navidadmod.Content;
import com.ashbis.navidadmod.DecoSpec;
import com.ashbis.navidadmod.NavidadMod;
import com.ashbis.navidadmod.TallSpec;
import com.ashbis.navidadmod.block.TallBlock;
import com.ashbis.navidadmod.block.ChristmasTreeBlock;
import com.ashbis.navidadmod.block.DecoBlock;
import com.ashbis.navidadmod.block.GiftBlock;
import com.ashbis.navidadmod.block.StarBlock;
import com.ashbis.navidadmod.block.StockingBlock;
import com.ashbis.navidadmod.block.TintDecoBlock;
import com.ashbis.navidadmod.block.WreathDoorBlock;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.properties.BlockSetType;
import net.minecraft.world.level.block.SoundType;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.material.MapColor;
import net.minecraftforge.registries.DeferredRegister;
import net.minecraftforge.registries.ForgeRegistries;
import net.minecraftforge.registries.RegistryObject;

public final class ModBlocks {
    public static final DeferredRegister<Block> BLOCKS = DeferredRegister.create(ForgeRegistries.BLOCKS, NavidadMod.MODID);

    /** Todos los arboles (3 tamaños x 6 acabados). TREE = pequeño verde. */
    public static final Map<String, RegistryObject<Block>> TREES = new LinkedHashMap<>();
    public static RegistryObject<Block> TREE;

    public static String treeName(int size, String color) {
        return (size == 0 && color.equals("green")) ? "christmas_tree" : "christmas_tree_" + Content.TREE_SIZES[size] + "_" + color;
    }

    static {
        for (int si = 0; si < Content.TREE_SIZES.length; si++) {
            final int size = si;
            final int center = Content.TREE_W[si] / 2;
            for (String color : Content.TREE_COLORS) {
                String name = treeName(si, color);
                RegistryObject<Block> ro = BLOCKS.register(name,
                        () -> new ChristmasTreeBlock(BlockBehaviour.Properties.of().mapColor(MapColor.COLOR_GREEN)
                                .strength(1.0F).sound(SoundType.GRASS).noOcclusion()
                                .lightLevel(s -> s.getValue(ChristmasTreeBlock.LIT) ? 14 : (s.getValue(ChristmasTreeBlock.DX) == center
                                        && s.getValue(ChristmasTreeBlock.DZ) == center) ? 10 : 0)
                                .isViewBlocking((s, l, p) -> false).isSuffocating((s, l, p) -> false), size));
                TREES.put(name, ro);
                if (name.equals("christmas_tree")) {
                    TREE = ro;
                }
            }
        }
    }

    /** Bloques de hojas decorables (verde y nevado). */
    public static final Map<String, RegistryObject<Block>> LEAF_DECOS = new LinkedHashMap<>();

    static {
        for (String n : new String[]{"leaf_deco_green", "leaf_deco_snow", "leaf_deco_white", "leaf_deco_pink", "leaf_deco_light_blue", "leaf_deco_black"}) {
            LEAF_DECOS.put(n, BLOCKS.register(n, () -> new com.ashbis.navidadmod.block.LeafDecoBlock(
                    BlockBehaviour.Properties.of().mapColor(MapColor.COLOR_GREEN).strength(0.3F).sound(SoundType.GRASS)
                            .noOcclusion().lightLevel(s -> s.getValue(ChristmasTreeBlock.LIT) ? 12 : 0)
                            .isViewBlocking((s, l, p) -> false).isSuffocating((s, l, p) -> false))));
        }
    }

    public static final RegistryObject<Block> STAR = BLOCKS.register("christmas_star",
            () -> new StarBlock(BlockBehaviour.Properties.of().mapColor(MapColor.GOLD)
                    .strength(0.5F).sound(SoundType.AMETHYST).noOcclusion().lightLevel(s -> 12)));

    public static final Map<String, RegistryObject<Block>> GIFTS = new LinkedHashMap<>();
    public static final Map<String, RegistryObject<Block>> DECOS = new LinkedHashMap<>();
    public static final Map<String, RegistryObject<Block>> TALLS = new LinkedHashMap<>();
    public static final List<RegistryObject<Block>> TINT_BLOCKS = new ArrayList<>();
    /** puerta vanilla -> puerta con corona */
    public static final Map<Block, RegistryObject<Block>> WREATH_DOORS = new LinkedHashMap<>();

    private static final Map<String, Block> TRAPDOORS = Map.ofEntries(
            Map.entry("oak", Blocks.OAK_TRAPDOOR), Map.entry("spruce", Blocks.SPRUCE_TRAPDOOR),
            Map.entry("birch", Blocks.BIRCH_TRAPDOOR), Map.entry("jungle", Blocks.JUNGLE_TRAPDOOR),
            Map.entry("acacia", Blocks.ACACIA_TRAPDOOR), Map.entry("dark_oak", Blocks.DARK_OAK_TRAPDOOR),
            Map.entry("mangrove", Blocks.MANGROVE_TRAPDOOR), Map.entry("cherry", Blocks.CHERRY_TRAPDOOR),
            Map.entry("bamboo", Blocks.BAMBOO_TRAPDOOR), Map.entry("crimson", Blocks.CRIMSON_TRAPDOOR),
            Map.entry("warped", Blocks.WARPED_TRAPDOOR), Map.entry("iron", Blocks.IRON_TRAPDOOR));

    private record DoorDef(String name, Block vanilla, BlockSetType type) {
    }

    private static final DoorDef[] DOOR_DEFS = {
            new DoorDef("oak", Blocks.OAK_DOOR, BlockSetType.OAK),
            new DoorDef("spruce", Blocks.SPRUCE_DOOR, BlockSetType.SPRUCE),
            new DoorDef("birch", Blocks.BIRCH_DOOR, BlockSetType.BIRCH),
            new DoorDef("jungle", Blocks.JUNGLE_DOOR, BlockSetType.JUNGLE),
            new DoorDef("acacia", Blocks.ACACIA_DOOR, BlockSetType.ACACIA),
            new DoorDef("dark_oak", Blocks.DARK_OAK_DOOR, BlockSetType.DARK_OAK),
            new DoorDef("mangrove", Blocks.MANGROVE_DOOR, BlockSetType.MANGROVE),
            new DoorDef("cherry", Blocks.CHERRY_DOOR, BlockSetType.CHERRY),
            new DoorDef("bamboo", Blocks.BAMBOO_DOOR, BlockSetType.BAMBOO),
            new DoorDef("crimson", Blocks.CRIMSON_DOOR, BlockSetType.CRIMSON),
            new DoorDef("warped", Blocks.WARPED_DOOR, BlockSetType.WARPED),
            new DoorDef("iron", Blocks.IRON_DOOR, BlockSetType.IRON),
    };

    public static final Map<Block, RegistryObject<Block>> WREATH_TRAPDOORS = new LinkedHashMap<>();

    public static Block wreathTrapdoorFor(Block vanilla) {
        RegistryObject<Block> r = WREATH_TRAPDOORS.get(vanilla);
        return r == null ? null : r.get();
    }

    public static Block wreathDoorFor(Block vanilla) {
        RegistryObject<Block> r = WREATH_DOORS.get(vanilla);
        return r == null ? null : r.get();
    }

    static {
        for (String tier : Content.GIFTS) {
            GIFTS.put(tier, BLOCKS.register("gift_" + tier,
                    () -> new GiftBlock(BlockBehaviour.Properties.of().mapColor(MapColor.COLOR_RED)
                            .strength(0.8F).sound(SoundType.WOOL).noOcclusion(), tier)));
        }
        for (DecoSpec spec : Content.DECOS) {
            RegistryObject<Block> ro = BLOCKS.register(spec.name(),
                    () -> {
                        BlockBehaviour.Properties props = BlockBehaviour.Properties.of().mapColor(MapColor.COLOR_GREEN)
                                .strength(0.5F).sound(SoundType.WOOL).noOcclusion().lightLevel(s -> spec.light());
                        if (spec.name().equals("stocking")) {
                            return new StockingBlock(props, spec);
                        }
                        return spec.tint() ? new TintDecoBlock(props, spec) : new DecoBlock(props, spec);
                    });
            DECOS.put(spec.name(), ro);
            if (spec.tint()) {
                TINT_BLOCKS.add(ro);
            }
        }
        for (TallSpec spec : Content.TALLS) {
            TALLS.put(spec.name(), BLOCKS.register(spec.name(),
                    () -> {
                        BlockBehaviour.Properties tp = tallProps(spec)
                                .strength(0.8F).sound(SoundType.WOOL).noOcclusion()
                                .lightLevel(s -> s.getValue(TallBlock.PART) == spec.parts() - 1 ? spec.light() : 0);
                        if (spec.name().equals("mailbox")) {
                            return new com.ashbis.navidadmod.mail.MailboxBlock(tp, spec);
                        }
                        if (spec.name().equals("send_box")) {
                            return new com.ashbis.navidadmod.mail.SendBoxBlock(tp, spec);
                        }
                        return new TallBlock(tp, spec);
                    }));
        }
        for (DoorDef d : DOOR_DEFS) {
            WREATH_DOORS.put(d.vanilla(), BLOCKS.register("wreath_" + d.name() + "_door",
                    () -> new WreathDoorBlock(BlockBehaviour.Properties.copy(d.vanilla()), d.vanilla(), d.type())));
            Block vt = TRAPDOORS.get(d.name());
            WREATH_TRAPDOORS.put(vt, BLOCKS.register("wreath_" + d.name() + "_trapdoor",
                    () -> new com.ashbis.navidadmod.block.WreathTrapdoorBlock(BlockBehaviour.Properties.copy(vt), vt, d.type())));
        }
    }

    private static BlockBehaviour.Properties tallProps(TallSpec spec) {
        BlockBehaviour.Properties p = BlockBehaviour.Properties.of().mapColor(MapColor.COLOR_RED);
        return spec.name().startsWith("cascade_") ? p.noCollission() : p;
    }

    private ModBlocks() {
    }
}
