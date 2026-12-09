package com.ashbis.navidadmod.client;

import com.ashbis.navidadmod.NavidadMod;
import com.ashbis.navidadmod.mail.SendBoxMenu;
import com.ashbis.navidadmod.registry.ModMenus;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.components.Button;
import net.minecraft.client.gui.screens.MenuScreens;
import net.minecraft.client.gui.screens.inventory.AbstractContainerScreen;
import net.minecraft.network.chat.Component;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.inventory.Slot;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;
import net.minecraftforge.fml.event.lifecycle.FMLClientSetupEvent;

/** Pantalla del buzon de envio: elige un buzon de la lista, pon el objeto y pulsa Enviar. */
public class SendBoxScreen extends AbstractContainerScreen<SendBoxMenu> {
    private static final int ROWS = 5;
    private static final int ROW_H = 14;
    private int selected = -1;
    private int offset = 0;

    public SendBoxScreen(SendBoxMenu menu, Inventory inv, Component title) {
        super(menu, inv, title);
        this.imageWidth = 176;
        this.imageHeight = 222;
        this.inventoryLabelY = 129;
        this.titleLabelY = 6;
    }

    @Override
    protected void init() {
        super.init();
        addRenderableWidget(Button.builder(Component.literal("Enviar"), b -> {
            if (selected >= 0 && minecraft != null && minecraft.gameMode != null) {
                minecraft.gameMode.handleInventoryButtonClick(menu.containerId, selected);
            }
        }).bounds(leftPos + 104, topPos + 106, 64, 20).build());
    }

    @Override
    public void render(GuiGraphics g, int mx, int my, float pt) {
        renderBackground(g);
        super.render(g, mx, my, pt);
        renderTooltip(g, mx, my);
    }

    private static void bevel(GuiGraphics g, int x1, int y1, int x2, int y2) {
        g.fill(x1, y1, x2, y2, 0xFF373737);
        g.fill(x1 + 1, y1 + 1, x2, y2, 0xFFFFFFFF);
        g.fill(x1 + 1, y1 + 1, x2 - 1, y2 - 1, 0xFF8B8B8B);
    }

    @Override
    protected void renderBg(GuiGraphics g, float pt, int mx, int my) {
        int x = leftPos, y = topPos;
        g.fill(x, y, x + imageWidth, y + imageHeight, 0xFF000000);
        g.fill(x + 1, y + 1, x + imageWidth - 1, y + imageHeight - 1, 0xFFC6C6C6);
        // lista de buzones
        g.fill(x + 7, y + 17, x + 169, y + 18 + ROWS * ROW_H, 0xFF373737);
        g.fill(x + 8, y + 18, x + 168, y + 18 + ROWS * ROW_H - 1, 0xFF1E1E1E);
        int n = menu.names.size();
        if (n == 0) {
            g.drawString(font, "No hay buzones con nombre.", x + 12, y + 22, 0xFFAAAAAA, false);
        }
        for (int i = 0; i < ROWS && offset + i < n; i++) {
            int idx = offset + i;
            int ry = y + 18 + i * ROW_H;
            boolean hover = mx >= x + 8 && mx < x + 168 && my >= ry && my < ry + ROW_H;
            if (idx == selected) {
                g.fill(x + 8, ry, x + 168, ry + ROW_H - 1, 0xFF2E7D32);
            } else if (hover) {
                g.fill(x + 8, ry, x + 168, ry + ROW_H - 1, 0xFF444444);
            }
            g.drawString(font, menu.names.get(idx), x + 12, ry + 3, 0xFFFFFFFF, false);
        }
        if (n > ROWS) {
            g.drawString(font, (offset + 1) + "-" + Math.min(n, offset + ROWS) + "/" + n, x + 134, y + 6, 0xFF404040, false);
        }
        // espacios
        for (Slot s : menu.slots) {
            bevel(g, x + s.x - 1, y + s.y - 1, x + s.x + 17, y + s.y + 17);
        }
    }

    @Override
    protected void renderLabels(GuiGraphics g, int mx, int my) {
        g.drawString(font, "Buzón de Envío", 8, 6, 0xFF404040, false);
        g.drawString(font, selected >= 0 && selected < menu.names.size()
                ? "Destino: " + menu.names.get(selected) : "Elige un buzón de la lista", 8, 95, 0xFF404040, false);
        g.drawString(font, "Objeto:", 8, 112, 0xFF404040, false);
        g.drawString(font, playerInventoryTitle, 8, inventoryLabelY, 0xFF404040, false);
    }

    @Override
    public boolean mouseClicked(double mx, double my, int btn) {
        if (btn == 0 && mx >= leftPos + 8 && mx < leftPos + 168) {
            int row = (int) ((my - (topPos + 18)) / ROW_H);
            int idx = offset + row;
            if (my >= topPos + 18 && row >= 0 && row < ROWS && idx < menu.names.size()) {
                selected = idx;
                return true;
            }
        }
        return super.mouseClicked(mx, my, btn);
    }

    @Override
    public boolean mouseScrolled(double mx, double my, double delta) {
        int max = Math.max(0, menu.names.size() - ROWS);
        offset = Math.max(0, Math.min(max, offset - (int) Math.signum(delta)));
        return true;
    }

    @Mod.EventBusSubscriber(modid = NavidadMod.MODID, bus = Mod.EventBusSubscriber.Bus.MOD, value = Dist.CLIENT)
    public static final class Setup {
        private Setup() {
        }

        @SubscribeEvent
        public static void clientSetup(FMLClientSetupEvent e) {
            e.enqueueWork(() -> MenuScreens.register(ModMenus.SEND_BOX.get(), SendBoxScreen::new));
        }
    }
}
