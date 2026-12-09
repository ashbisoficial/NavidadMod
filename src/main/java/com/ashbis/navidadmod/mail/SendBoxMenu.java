package com.ashbis.navidadmod.mail;

import com.ashbis.navidadmod.registry.ModBlocks;
import com.ashbis.navidadmod.registry.ModMenus;
import net.minecraft.network.FriendlyByteBuf;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.Container;
import net.minecraft.world.SimpleContainer;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.inventory.AbstractContainerMenu;
import net.minecraft.world.inventory.ContainerLevelAccess;
import net.minecraft.world.inventory.Slot;
import net.minecraft.world.item.ItemStack;

import java.util.ArrayList;
import java.util.List;

/** Menu del buzon de envio: un espacio para el objeto y la lista de buzones (el boton Enviar usa clickMenuButton). */
public class SendBoxMenu extends AbstractContainerMenu {
    public final List<String> names;
    private final Container box = new SimpleContainer(1);
    private final ContainerLevelAccess access;

    public SendBoxMenu(int id, Inventory inv, List<String> names, ContainerLevelAccess access) {
        super(ModMenus.SEND_BOX.get(), id);
        this.names = names;
        this.access = access;
        addSlot(new Slot(box, 0, 80, 108));
        for (int r = 0; r < 3; r++) {
            for (int c = 0; c < 9; c++) {
                addSlot(new Slot(inv, 9 + r * 9 + c, 8 + c * 18, 140 + r * 18));
            }
        }
        for (int c = 0; c < 9; c++) {
            addSlot(new Slot(inv, c, 8 + c * 18, 198));
        }
    }

    public static SendBoxMenu fromNetwork(int id, Inventory inv, FriendlyByteBuf buf) {
        int n = buf.readVarInt();
        List<String> names = new ArrayList<>();
        for (int i = 0; i < n; i++) {
            names.add(buf.readUtf());
        }
        return new SendBoxMenu(id, inv, names, ContainerLevelAccess.NULL);
    }

    @Override
    public boolean clickMenuButton(Player player, int index) {
        if (!(player instanceof ServerPlayer sp) || index < 0 || index >= names.size()) {
            return false;
        }
        ItemStack st = box.getItem(0);
        if (st.isEmpty()) {
            sp.displayClientMessage(Component.literal("Pon primero el objeto en el espacio."), true);
            return false;
        }
        MailStore store = MailStore.get(sp.server);
        MailStore.Box target = store.byName(names.get(index));
        if (target == null) {
            sp.displayClientMessage(Component.literal("Ese buzón ya no existe."), true);
            return false;
        }
        if (!store.deliver(target, st.copy())) {
            sp.displayClientMessage(Component.literal("El buzón \"" + target.name + "\" está lleno."), true);
            return false;
        }
        box.setItem(0, ItemStack.EMPTY);
        sp.displayClientMessage(Component.literal("Enviado a \"" + target.name + "\"."), true);
        return true;
    }

    @Override
    public ItemStack quickMoveStack(Player player, int index) {
        Slot slot = slots.get(index);
        if (slot == null || !slot.hasItem()) {
            return ItemStack.EMPTY;
        }
        ItemStack stack = slot.getItem();
        ItemStack copy = stack.copy();
        if (index == 0) {
            if (!moveItemStackTo(stack, 1, slots.size(), true)) {
                return ItemStack.EMPTY;
            }
        } else if (!moveItemStackTo(stack, 0, 1, false)) {
            return ItemStack.EMPTY;
        }
        if (stack.isEmpty()) {
            slot.setByPlayer(ItemStack.EMPTY);
        } else {
            slot.setChanged();
        }
        return copy;
    }

    @Override
    public boolean stillValid(Player player) {
        return stillValid(access, player, ModBlocks.DECOS.get("send_box").get());
    }

    @Override
    public void removed(Player player) {
        super.removed(player);
        clearContainer(player, box);
    }
}
