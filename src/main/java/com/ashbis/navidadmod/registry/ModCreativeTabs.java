package com.ashbis.navidadmod.registry;

import com.ashbis.navidadmod.NavidadMod;
import net.minecraft.network.chat.Component;
import net.minecraft.world.item.CreativeModeTab;
import net.minecraft.world.item.ItemStack;
import net.minecraftforge.registries.DeferredRegister;
import net.minecraft.core.registries.Registries;
import net.minecraftforge.registries.RegistryObject;

public final class ModCreativeTabs {
    public static final DeferredRegister<CreativeModeTab> TABS =
            DeferredRegister.create(Registries.CREATIVE_MODE_TAB, NavidadMod.MODID);

    public static final RegistryObject<CreativeModeTab> NAVIDAD = TABS.register("navidad",
            () -> CreativeModeTab.builder()
                    .title(Component.translatable("itemGroup.navidadmod"))
                    .icon(() -> new ItemStack(ModItems.TREE.get()))
                    .displayItems((params, out) -> ModItems.ITEMS.getEntries().forEach(i -> out.accept(i.get())))
                    .build());

    private ModCreativeTabs() {
    }
}
