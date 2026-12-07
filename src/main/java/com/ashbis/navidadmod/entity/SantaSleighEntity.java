package com.ashbis.navidadmod.entity;

import com.ashbis.navidadmod.registry.ModItems;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.network.protocol.Packet;
import net.minecraft.network.protocol.game.ClientGamePacketListener;
import net.minecraft.tags.DamageTypeTags;
import net.minecraft.util.Mth;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.MoverType;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.network.NetworkHooks;

/**
 * Trineo volador de Santa con renos. Solo el staff (permiso nivel 2) lo puede subir o usar.
 * W acelera hacia donde mira el jugador (sube o baja segun el pitch), S frena/reversa, shift baja del trineo.
 * El movimiento lo calcula el servidor; el cliente solo interpola.
 */
public class SantaSleighEntity extends Entity {
    private static final double MAX_SPEED = 1.0;
    private double speed = 0;
    private int lerpSteps;
    private double lx, ly, lz, lyr, lxr;

    public SantaSleighEntity(EntityType<? extends SantaSleighEntity> type, Level level) {
        super(type, level);
        this.noCulling = true;
    }

    @Override
    protected void defineSynchedData() {
    }

    @Override
    protected void readAdditionalSaveData(CompoundTag tag) {
    }

    @Override
    protected void addAdditionalSaveData(CompoundTag tag) {
    }

    @Override
    public Packet<ClientGamePacketListener> getAddEntityPacket() {
        return NetworkHooks.getEntitySpawningPacket(this);
    }

    @Override
    public boolean isNoGravity() {
        return true;
    }

    @Override
    public boolean isPickable() {
        return !isRemoved();
    }

    @Override
    protected boolean canAddPassenger(Entity passenger) {
        if (getPassengers().size() >= 4) {
            return false;
        }
        if (passenger instanceof Player p && p.hasPermissions(2)) {
            return true;
        }
        // los demas jugadores solo suben si ya hay un staff al volante
        return getDriver() != null;
    }

    /** Conductor: el primer pasajero que sea staff (nivel 2). */
    private Player getDriver() {
        for (Entity e : getPassengers()) {
            if (e instanceof Player p && p.hasPermissions(2)) {
                return p;
            }
        }
        return null;
    }

    @Override
    public InteractionResult interact(Player player, InteractionHand hand) {
        if (player.isSecondaryUseActive()) {
            return InteractionResult.PASS;
        }
        if (!level().isClientSide) {
            if (player.startRiding(this)) {
                return InteractionResult.CONSUME;
            }
            if (!player.hasPermissions(2) && getPassengers().size() < 4) {
                player.displayClientMessage(Component.translatable("message.navidadmod.need_driver"), true);
            }
            return InteractionResult.PASS;
        }
        return InteractionResult.SUCCESS;
    }

    @Override
    public boolean hurt(DamageSource source, float amount) {
        if (isRemoved() || level().isClientSide) {
            return false;
        }
        boolean staff = source.getEntity() instanceof Player p && p.hasPermissions(2);
        if (staff || source.is(DamageTypeTags.BYPASSES_INVULNERABILITY)) {
            if (!(source.getEntity() instanceof Player p) || !p.isCreative()) {
                spawnAtLocation(ModItems.SANTA_SLEIGH.get());
            }
            ejectPassengers();
            discard();
            return true;
        }
        return false;
    }

    @Override
    public void lerpTo(double x, double y, double z, float yRot, float xRot, int steps, boolean teleport) {
        this.lx = x;
        this.ly = y;
        this.lz = z;
        this.lyr = yRot;
        this.lxr = xRot;
        this.lerpSteps = 3;
    }

    @Override
    public void tick() {
        super.tick();
        if (level().isClientSide) {
            if (lerpSteps > 0) {
                double nx = getX() + (lx - getX()) / lerpSteps;
                double ny = getY() + (ly - getY()) / lerpSteps;
                double nz = getZ() + (lz - getZ()) / lerpSteps;
                float yr = getYRot() + (float) Mth.wrapDegrees(lyr - getYRot()) / lerpSteps;
                float xr = getXRot() + (float) (lxr - getXRot()) / lerpSteps;
                lerpSteps--;
                setPos(nx, ny, nz);
                setRot(yr, xr);
            }
            return;
        }
        fallDistance = 0;
        for (Entity rider : getPassengers()) {
            rider.fallDistance = 0;
        }
        Player driver = getDriver();
        if (driver != null) {
            float diff = Mth.wrapDegrees(driver.getYRot() - getYRot());
            setYRot(getYRot() + Mth.clamp(diff, -8.0F, 8.0F));
            setXRot(Mth.clamp(driver.getXRot() * 0.5F, -30.0F, 30.0F));
            float fwd = driver.zza;
            if (fwd > 0) {
                speed = Math.min(MAX_SPEED, speed + 0.05);
            } else if (fwd < 0) {
                speed = Math.max(-0.3, speed - 0.07);
            } else {
                speed *= 0.93;
                if (Math.abs(speed) < 0.01) {
                    speed = 0;
                }
            }
            Vec3 dir = Vec3.directionFromRotation(driver.getXRot(), getYRot());
            setDeltaMovement(dir.scale(speed));
        } else {
            speed *= 0.9;
            setDeltaMovement(getDeltaMovement().scale(0.9));
        }
        move(MoverType.SELF, getDeltaMovement());
        if (horizontalCollision || verticalCollision) {
            speed *= 0.5;
        }
    }

    @Override
    protected void positionRider(Entity passenger, MoveFunction f) {
        if (!hasPassenger(passenger)) {
            return;
        }
        Player drv = getDriver();
        int idx;
        if (passenger == drv) {
            idx = 0;
        } else {
            idx = 1;
            for (Entity e : getPassengers()) {
                if (e == passenger) {
                    break;
                }
                if (e != drv) {
                    idx++;
                }
            }
            if (drv == null) {
                idx = Math.min(idx, 3);
            }
        }
        // 0 = conductor al frente; 1 y 2 = fila del medio; 3 = atras
        double[][] seats = {{0.0, 0.55}, {-0.42, -0.15}, {0.42, -0.15}, {0.0, -0.8}};
        double[] st = seats[Math.min(Math.max(idx, 0), 3)];
        float yaw = getYRot() * ((float) Math.PI / 180F);
        double dx = -Mth.sin(yaw) * st[1] - Mth.cos(yaw) * st[0];
        double dz = Mth.cos(yaw) * st[1] - Mth.sin(yaw) * st[0];
        f.accept(passenger, getX() + dx, getY() + 0.66 + passenger.getMyRidingOffset(), getZ() + dz);
    }
}
