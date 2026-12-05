package com.ashbis.navidadmod.registry;

import com.ashbis.navidadmod.Content;
import com.ashbis.navidadmod.DecoSpec;
import com.ashbis.navidadmod.NavidadMod;
import com.ashbis.navidadmod.block.ChristmasTreeBlock;
import com.ashbis.navidadmod.block.DecoBlock;
import com.ashbis.navidadmod.block.GiftBlock;
import com.ashbis.navidadmod.block.StarBlock;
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

    public static final RegistryObject<Block> TREE = BLOCKS.register("christmas_tree",
            () -> new ChristmasTreeBlock(BlockBehaviour.Properties.of().mapColor(MapColor.COLOR_GREEN)
                    .strength(1.0F).sound(SoundType.GRASS).noOcclusion()
                    .isViewBlocking((s, l, p) -> false).isSuffocating((s, l, p) -> false)));

    public static final RegistryObject<Block> STAR = BLOCKS.register("christmas_star",
            () -> new StarBlock(BlockBehaviour.Properties.of().mapColor(MapColor.GOLD)
                    .strength(0.5F).sound(SoundType.AMETHYST).noOcclusion().lightLevel(s -> 12)));

    public static final Map<String, RegistryObject<Block>> GIFTS = new LinkedHashMap<>();
    public static final Map<String, RegistryObject<Block>> DECOS = new LinkedHashMap<>();
    public static final List<RegistryObject<Block>> TINT_BLOCKS = new ArrayList<>();
    /** puerta vanilla -> puerta con corona */
    public static final Map<Block, RegistryObject<Block>> WREATH_DOORS = new LinkedHashMap<>();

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
                        return spec.tint() ? new TintDecoBlock(props, spec) : new DecoBlock(props, spec);
                    });
            DECOS.put(spec.name(), ro);
            if (spec.tint()) {
                TINT_BLOCKS.add(ro);
            }
        }
        for (DoorDef d : DOOR_DEFS) {
            WREATH_DOORS.put(d.vanilla(), BLOCKS.register("wreath_" + d.name() + "_door",
                    () -> new WreathDoorBlock(BlockBehaviour.Properties.copy(d.vanilla()), d.vanilla(), d.type())));
        }
    }

    private ModBlocks() {
    }
}
