package com.ashbis.navidadmod.registry;

import com.ashbis.navidadmod.NavidadMod;
import com.ashbis.navidadmod.mail.SendBoxMenu;
import net.minecraft.world.inventory.MenuType;
import net.minecraftforge.common.extensions.IForgeMenuType;
import net.minecraftforge.registries.DeferredRegister;
import net.minecraftforge.registries.ForgeRegistries;
import net.minecraftforge.registries.RegistryObject;

public final class ModMenus {
    public static final DeferredRegister<MenuType<?>> MENUS = DeferredRegister.create(ForgeRegistries.MENU_TYPES, NavidadMod.MODID);
    public static final RegistryObject<MenuType<SendBoxMenu>> SEND_BOX =
            MENUS.register("send_box", () -> IForgeMenuType.create(SendBoxMenu::fromNetwork));

    private ModMenus() {
    }
}
