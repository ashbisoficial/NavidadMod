package com.ashbis.navidadmod.block;

import com.ashbis.navidadmod.registry.ModBlockEntities;
import java.util.ArrayList;
import java.util.List;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.ListTag;
import net.minecraft.nbt.Tag;
import net.minecraft.network.protocol.Packet;
import net.minecraft.network.protocol.game.ClientGamePacketListener;
import net.minecraft.network.protocol.game.ClientboundBlockEntityDataPacket;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;

/** Guarda los adornos colgados en una celda del arbol. */
public class TreeBlockEntity extends BlockEntity {
    public static final int MAX_PER_CELL = 48;

    public record Ornament(ItemStack stack, float x, float y, float z, int dir) {
    }

    private final List<Ornament> ornaments = new ArrayList<>();

    public TreeBlockEntity(BlockPos pos, BlockState state) {
        super(ModBlockEntities.TREE.get(), pos, state);
    }

    public List<Ornament> getOrnaments() {
        return ornaments;
    }

    public boolean add(ItemStack stack, Vec3 local, Direction face) {
        if (ornaments.size() >= MAX_PER_CELL) {
            return false;
        }
        ornaments.add(new Ornament(stack, (float) local.x, (float) local.y, (float) local.z, face.get3DDataValue()));
        sync();
        return true;
    }

    public boolean hasNear(Vec3 local, double maxDist) {
        for (Ornament o : ornaments) {
            if (local.distanceToSqr(o.x(), o.y(), o.z()) <= maxDist * maxDist) {
                return true;
            }
        }
        return false;
    }

    /** Quita el adorno mas cercano a 'local' si esta a menos de maxDist bloques. */
    public ItemStack removeNearest(Vec3 local, double maxDist) {
        Ornament best = null;
        double bd = maxDist * maxDist;
        for (Ornament o : ornaments) {
            double d = local.distanceToSqr(o.x(), o.y(), o.z());
            if (d < bd) {
                bd = d;
                best = o;
            }
        }
        if (best == null) {
            return ItemStack.EMPTY;
        }
        ornaments.remove(best);
        sync();
        return best.stack().copy();
    }

    public void dropAll(Level level, BlockPos pos) {
        for (Ornament o : ornaments) {
            Block.popResource(level, pos, o.stack().copy());
        }
        ornaments.clear();
    }

    private void sync() {
        setChanged();
        if (level != null && !level.isClientSide) {
            BlockState st = getBlockState();
            boolean lit = !ornaments.isEmpty();
            if (st.hasProperty(ChristmasTreeBlock.LIT) && st.getValue(ChristmasTreeBlock.LIT) != lit) {
                level.setBlock(worldPosition, st.setValue(ChristmasTreeBlock.LIT, lit), Block.UPDATE_ALL);
            }
        }
        if (level != null) {
            level.sendBlockUpdated(worldPosition, getBlockState(), getBlockState(), Block.UPDATE_ALL);
        }
    }

    @Override
    protected void saveAdditional(CompoundTag tag) {
        super.saveAdditional(tag);
        ListTag list = new ListTag();
        for (Ornament o : ornaments) {
            CompoundTag c = new CompoundTag();
            c.put("Item", o.stack().save(new CompoundTag()));
            c.putFloat("X", o.x());
            c.putFloat("Y", o.y());
            c.putFloat("Z", o.z());
            c.putByte("Dir", (byte) o.dir());
            list.add(c);
        }
        tag.put("Ornaments", list);
    }

    @Override
    public void load(CompoundTag tag) {
        super.load(tag);
        ornaments.clear();
        ListTag list = tag.getList("Ornaments", Tag.TAG_COMPOUND);
        for (int i = 0; i < list.size(); i++) {
            CompoundTag c = list.getCompound(i);
            ItemStack s = ItemStack.of(c.getCompound("Item"));
            if (!s.isEmpty()) {
                ornaments.add(new Ornament(s, c.getFloat("X"), c.getFloat("Y"), c.getFloat("Z"), c.getByte("Dir")));
            }
        }
    }

    @Override
    public CompoundTag getUpdateTag() {
        return saveWithoutMetadata();
    }

    @Override
    public Packet<ClientGamePacketListener> getUpdatePacket() {
        return ClientboundBlockEntityDataPacket.create(this);
    }
}
