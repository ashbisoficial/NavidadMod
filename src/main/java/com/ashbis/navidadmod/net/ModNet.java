package com.ashbis.navidadmod.net;

import com.ashbis.navidadmod.NavidadMod;
import com.ashbis.navidadmod.ServerConfig;
import net.minecraft.network.FriendlyByteBuf;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerPlayer;
import net.minecraftforge.network.NetworkEvent;
import net.minecraftforge.network.NetworkRegistry;
import net.minecraftforge.network.PacketDistributor;
import net.minecraftforge.network.simple.SimpleChannel;

import java.util.function.Supplier;

public final class ModNet {
    private static final String VERSION = "1";
    public static final SimpleChannel CHANNEL = NetworkRegistry.newSimpleChannel(
            new ResourceLocation(NavidadMod.MODID, "main"), () -> VERSION, VERSION::equals, VERSION::equals);

    private ModNet() {
    }

    public static void init() {
        CHANNEL.registerMessage(0, SnowPacket.class, SnowPacket::encode, SnowPacket::decode, SnowPacket::handle);
    }

    public static void sendToAll() {
        CHANNEL.send(PacketDistributor.ALL.noArg(), new SnowPacket(ServerConfig.SNOW_ENABLED.get()));
    }

    public static void sendTo(ServerPlayer p) {
        CHANNEL.send(PacketDistributor.PLAYER.with(() -> p), new SnowPacket(ServerConfig.SNOW_ENABLED.get()));
    }

    public record SnowPacket(boolean enabled) {
        static void encode(SnowPacket p, FriendlyByteBuf b) {
            b.writeBoolean(p.enabled);
        }

        static SnowPacket decode(FriendlyByteBuf b) {
            return new SnowPacket(b.readBoolean());
        }

        static void handle(SnowPacket p, Supplier<NetworkEvent.Context> ctx) {
            ctx.get().enqueueWork(() -> SnowState.serverSnow = p.enabled);
            ctx.get().setPacketHandled(true);
        }
    }
}
