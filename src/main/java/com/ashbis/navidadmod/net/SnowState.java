package com.ashbis.navidadmod.net;

/** Estado de la nieve segun el servidor (lado cliente). Por defecto activa. */
public final class SnowState {
    public static volatile boolean serverSnow = true;
    public static volatile boolean serverStorm = false;

    private SnowState() {
    }
}
