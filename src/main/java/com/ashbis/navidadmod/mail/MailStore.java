package com.ashbis.navidadmod.mail;

import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.ListTag;
import net.minecraft.nbt.Tag;
import net.minecraft.server.MinecraftServer;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.saveddata.SavedData;

import java.util.ArrayList;
import java.util.List;
import java.util.Locale;

/** Buzones con nombre y su contenido. Archivo propio: data/navidadmod_mailboxes.dat. */
public class MailStore extends SavedData {
    public static final int MAX_ITEMS = 27;
    public static final int MAX_NAME = 24;

    public static final class Box {
        public String name;
        public final String dim;
        public final long pos;
        public final List<ItemStack> items = new ArrayList<>();

        Box(String name, String dim, long pos) {
            this.name = name;
            this.dim = dim;
            this.pos = pos;
        }
    }

    private final List<Box> boxes = new ArrayList<>();

    public static MailStore get(MinecraftServer server) {
        return server.overworld().getDataStorage().computeIfAbsent(MailStore::load, MailStore::new, "navidadmod_mailboxes");
    }

    public List<Box> all() {
        return boxes;
    }

    public Box byName(String name) {
        String k = name.toLowerCase(Locale.ROOT);
        for (Box b : boxes) {
            if (b.name.toLowerCase(Locale.ROOT).equals(k)) {
                return b;
            }
        }
        return null;
    }

    public Box byPos(String dim, long pos) {
        for (Box b : boxes) {
            if (b.pos == pos && b.dim.equals(dim)) {
                return b;
            }
        }
        return null;
    }

    /** Pone o cambia el nombre del buzon en esa posicion. Devuelve false si el nombre ya lo usa otro buzon. */
    public boolean name(String dim, long pos, String name) {
        Box other = byName(name);
        Box mine = byPos(dim, pos);
        if (other != null && other != mine) {
            return false;
        }
        if (mine == null) {
            boxes.add(new Box(name, dim, pos));
        } else {
            mine.name = name;
        }
        setDirty();
        return true;
    }

    public List<ItemStack> removeBox(String dim, long pos) {
        Box b = byPos(dim, pos);
        if (b == null) {
            return List.of();
        }
        boxes.remove(b);
        setDirty();
        return b.items;
    }

    public boolean deliver(Box b, ItemStack st) {
        if (b.items.size() >= MAX_ITEMS) {
            return false;
        }
        b.items.add(st);
        setDirty();
        return true;
    }

    public List<ItemStack> takeAll(Box b) {
        List<ItemStack> out = new ArrayList<>(b.items);
        b.items.clear();
        setDirty();
        return out;
    }

    public static MailStore load(CompoundTag tag) {
        MailStore s = new MailStore();
        for (Tag t : tag.getList("boxes", Tag.TAG_COMPOUND)) {
            CompoundTag c = (CompoundTag) t;
            Box b = new Box(c.getString("name"), c.getString("dim"), c.getLong("pos"));
            for (Tag it : c.getList("items", Tag.TAG_COMPOUND)) {
                ItemStack st = ItemStack.of((CompoundTag) it);
                if (!st.isEmpty()) {
                    b.items.add(st);
                }
            }
            s.boxes.add(b);
        }
        return s;
    }

    @Override
    public CompoundTag save(CompoundTag tag) {
        ListTag list = new ListTag();
        for (Box b : boxes) {
            CompoundTag c = new CompoundTag();
            c.putString("name", b.name);
            c.putString("dim", b.dim);
            c.putLong("pos", b.pos);
            ListTag items = new ListTag();
            for (ItemStack st : b.items) {
                items.add(st.save(new CompoundTag()));
            }
            c.put("items", items);
            list.add(c);
        }
        tag.put("boxes", list);
        return tag;
    }
}
