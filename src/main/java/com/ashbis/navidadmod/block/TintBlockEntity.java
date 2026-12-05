package com.ashbis.navidadmod.block;

import com.ashbis.navidadmod.registry.ModBlockEntities;
import net.minecraft.core.BlockPos;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.protocol.Packet;
import net.minecraft.network.protocol.game.ClientGamePacketListener;
import net.minecraft.network.protocol.game.ClientboundBlockEntityDataPacket;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockState;

/** Guarda el color (tinte) de las luces/lamparas tintables. */
public class TintBlockEntity extends BlockEntity {
    private int color = 0xFFFFFF;

    public TintBlockEntity(BlockPos pos, BlockState state) {
        super(ModBlockEntities.TINT.get(), pos, state);
    }

    public int getColor() {
        return color;
    }

    public void setColor(int c) {
        this.color = c & 0xFFFFFF;
        setChanged();
        if (level != null) {
            level.sendBlockUpdated(worldPosition, getBlockState(), getBlockState(), Block.UPDATE_ALL);
        }
    }

    @Override
    protected void saveAdditional(CompoundTag tag) {
        super.saveAdditional(tag);
        tag.putInt("Color", color);
    }

    @Override
    public void load(CompoundTag tag) {
        super.load(tag);
        color = tag.contains("Color") ? tag.getInt("Color") : 0xFFFFFF;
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
