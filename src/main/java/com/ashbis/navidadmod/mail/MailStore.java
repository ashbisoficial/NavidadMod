package com.ashbis.navidadmod.mail;

import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.ListTag;
import net.minecraft.nbt.Tag;
import net.minecraft.server.MinecraftServer;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.saveddata.SavedData;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;

/** Cartas pendientes por jugador. Archivo propio: data/navidadmod_mail.dat (no toca nada existente). */
public class MailStore extends SavedData {
    public static final int MAX_PER_PLAYER = 27;
    private final Map<UUID, List<ItemStack>> mail = new HashMap<>();

    public static MailStore get(MinecraftServer server) {
        return server.overworld().getDataStorage().computeIfAbsent(MailStore::load, MailStore::new, "navidadmod_mail");
    }

    public int count(UUID id) {
        return mail.getOrDefault(id, List.of()).size();
    }

    public boolean add(UUID id, ItemStack stack) {
        List<ItemStack> l = mail.computeIfAbsent(id, k -> new ArrayList<>());
        if (l.size() >= MAX_PER_PLAYER) {
            return false;
        }
        l.add(stack);
        setDirty();
        return true;
    }

    public List<ItemStack> takeAll(UUID id) {
        List<ItemStack> l = mail.remove(id);
        if (l != null) {
            setDirty();
        }
        return l == null ? List.of() : l;
    }

    public static MailStore load(CompoundTag tag) {
        MailStore s = new MailStore();
        CompoundTag all = tag.getCompound("mail");
        for (String k : all.getAllKeys()) {
            try {
                UUID id = UUID.fromString(k);
                List<ItemStack> l = new ArrayList<>();
                for (Tag t : all.getList(k, Tag.TAG_COMPOUND)) {
                    ItemStack st = ItemStack.of((CompoundTag) t);
                    if (!st.isEmpty()) {
                        l.add(st);
                    }
                }
                s.mail.put(id, l);
            } catch (IllegalArgumentException ignored) {
            }
        }
        return s;
    }

    @Override
    public CompoundTag save(CompoundTag tag) {
        CompoundTag all = new CompoundTag();
        for (Map.Entry<UUID, List<ItemStack>> e : mail.entrySet()) {
            ListTag lt = new ListTag();
            for (ItemStack st : e.getValue()) {
                lt.add(st.save(new CompoundTag()));
            }
            all.put(e.getKey().toString(), lt);
        }
        tag.put("mail", all);
        return tag;
    }
}
