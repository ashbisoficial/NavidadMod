package com.ashbis.navidadmod;

import com.ashbis.navidadmod.registry.ModBlockEntities;
import com.ashbis.navidadmod.registry.ModBlocks;
import com.ashbis.navidadmod.registry.ModCreativeTabs;
import com.ashbis.navidadmod.registry.ModItems;
import net.minecraftforge.eventbus.api.IEventBus;
import net.minecraftforge.fml.common.Mod;
import net.minecraftforge.fml.javafmlmod.FMLJavaModLoadingContext;

@Mod(NavidadMod.MODID)
public class NavidadMod {
    public static final String MODID = "navidadmod";

    public NavidadMod() {
        IEventBus bus = FMLJavaModLoadingContext.get().getModEventBus();
        ModBlocks.BLOCKS.register(bus);
        com.ashbis.navidadmod.registry.ModEntities.ENTITIES.register(bus);
        ModItems.ITEMS.register(bus);
        ModBlockEntities.BLOCK_ENTITIES.register(bus);
        com.ashbis.navidadmod.registry.ModMenus.MENUS.register(bus);
        ModCreativeTabs.TABS.register(bus);
        net.minecraftforge.fml.ModLoadingContext.get().registerConfig(
                net.minecraftforge.fml.config.ModConfig.Type.CLIENT, ClientConfig.SPEC);
        net.minecraftforge.fml.ModLoadingContext.get().registerConfig(
                net.minecraftforge.fml.config.ModConfig.Type.COMMON, ServerConfig.SPEC);
        com.ashbis.navidadmod.net.ModNet.init();
    }
}
