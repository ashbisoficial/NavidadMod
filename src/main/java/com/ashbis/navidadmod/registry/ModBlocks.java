package com.ashbis.navidadmod.registry;

import com.ashbis.navidadmod.Content;
import com.ashbis.navidadmod.DecoSpec;
import com.ashbis.navidadmod.NavidadMod;
import com.ashbis.navidadmod.block.ChristmasTreeBlock;
import com.ashbis.navidadmod.block.DecoBlock;
import com.ashbis.navidadmod.block.GiftBlock;
import com.ashbis.navidadmod.block.StarBlock;
import java.util.LinkedHashMap;
import java.util.Map;
import net.minecraft.world.level.block.Block;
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

    static {
        for (String tier : Content.GIFTS) {
            GIFTS.put(tier, BLOCKS.register("gift_" + tier,
                    () -> new GiftBlock(BlockBehaviour.Properties.of().mapColor(MapColor.COLOR_RED)
                            .strength(0.8F).sound(SoundType.WOOL).noOcclusion(), tier)));
        }
        for (DecoSpec spec : Content.DECOS) {
            DECOS.put(spec.name(), BLOCKS.register(spec.name(),
                    () -> new DecoBlock(BlockBehaviour.Properties.of().mapColor(MapColor.COLOR_GREEN)
                            .strength(0.5F).sound(SoundType.WOOL).noOcclusion()
                            .lightLevel(s -> spec.light()), spec)));
        }
    }

    private ModBlocks() {
    }
}
