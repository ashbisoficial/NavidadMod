package com.ashbis.navidadmod.block;

import com.ashbis.navidadmod.registry.ModBlockEntities;
import java.util.ArrayList;
import java.util.List;
import java.util.UUID;
import javax.annotation.Nullable;
import net.minecraft.core.BlockPos;
import net.minecraft.core.NonNullList;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.ContainerHelper;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.inventory.AbstractContainerMenu;
import net.minecraft.world.inventory.ChestMenu;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.entity.RandomizableContainerBlockEntity;
import net.minecraft.world.level.block.state.BlockState;

/**
 * Contenido de un regalo (blind box). 27 slots que el staff puede editar (agachado + mano vacia, nivel 2).
 * Al abrirse sale UN objeto al azar de lo que contenga. Si esta vacio usa la loot table de su color:
 * data/navidadmod/loot_tables/gifts/&lt;color&gt;.json (editable con un datapack).
 * Con la etiqueta NBT GiveAll:1b entrega todo el contenido en vez de uno solo.
 */
public class GiftBlockEntity extends RandomizableContainerBlockEntity {
    private NonNullList<ItemStack> items = NonNullList.withSize(27, ItemStack.EMPTY);
    private boolean giveAll = false;
    @Nullable
    private UUID opener;

    public GiftBlockEntity(BlockPos pos, BlockState state) {
        super(ModBlockEntities.GIFT.get(), pos, state);
    }

    public void setOpener(@Nullable UUID id) {
        this.opener = id;
    }

    @Nullable
    public UUID getOpener() {
        return opener;
    }

    /** Calcula y vacia el premio. */
    public List<ItemStack> roll(@Nullable Player player, ResourceLocation defaultTable) {
        if (this.lootTable == null && items.stream().allMatch(ItemStack::isEmpty)) {
            this.lootTable = defaultTable;
        }
        unpackLootTable(player);
        List<ItemStack> filled = new ArrayList<>();
        for (ItemStack s : items) {
            if (!s.isEmpty()) {
                filled.add(s.copy());
            }
        }
        items = NonNullList.withSize(27, ItemStack.EMPTY);
        if (filled.size() <= 1 || giveAll || level == null) {
            return filled;
        }
        List<ItemStack> one = new ArrayList<>();
        one.add(filled.get(level.random.nextInt(filled.size())));
        return one;
    }

    @Override
    protected NonNullList<ItemStack> getItems() {
        return items;
    }

    @Override
    protected void setItems(NonNullList<ItemStack> list) {
        this.items = list;
    }

    @Override
    protected Component getDefaultName() {
        return Component.translatable("container.navidadmod.gift");
    }

    @Override
    protected AbstractContainerMenu createMenu(int id, Inventory inv) {
        return ChestMenu.threeRows(id, inv, this);
    }

    @Override
    public int getContainerSize() {
        return 27;
    }

    @Override
    public void load(CompoundTag tag) {
        super.load(tag);
        items = NonNullList.withSize(27, ItemStack.EMPTY);
        if (!tryLoadLootTable(tag)) {
            ContainerHelper.loadAllItems(tag, items);
        }
        giveAll = tag.getBoolean("GiveAll");
    }

    @Override
    protected void saveAdditional(CompoundTag tag) {
        super.saveAdditional(tag);
        if (!trySaveLootTable(tag)) {
            ContainerHelper.saveAllItems(tag, items);
        }
        if (giveAll) {
            tag.putBoolean("GiveAll", true);
        }
    }
}
