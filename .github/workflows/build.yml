from pathlib import Path
import json
import textwrap

ROOT = Path(".")

def write(path, content):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(textwrap.dedent(content).lstrip(), encoding="utf-8")
    print(f"Created: {path}")

write("settings.gradle", """
pluginManagement {
    repositories {
        maven { url = 'https://maven.fabricmc.net/' }
        gradlePluginPortal()
        mavenCentral()
    }
}
rootProject.name = 'Visuals'
""")

write("build.gradle", """
plugins {
    id 'fabric-loom' version '1.14.10'
}

group = 'visuals'
version = '1.0.0'

base {
    archivesName = 'Visuals'
}

dependencies {
    minecraft 'com.mojang:minecraft:1.21.11'
    mappings loom.officialMojangMappings()
    modImplementation 'net.fabricmc:fabric-loader:0.18.1'
    modImplementation 'net.fabricmc.fabric-api:fabric-api:0.141.7+1.21.11'
}

java {
    toolchain {
        languageVersion = JavaLanguageVersion.of(21)
    }
}
""")

write("gradle.properties", """
org.gradle.jvmargs=-Xmx2G
org.gradle.parallel=true
org.gradle.caching=true
""")

write("src/main/resources/fabric.mod.json", json.dumps({
    "schemaVersion": 1,
    "id": "visuals",
    "version": "1.0.0",
    "name": "Visuals",
    "description": "Visual customization mod",
    "environment": "client",
    "entrypoints": {
        "client": ["visuals.VisualsClient"]
    },
    "depends": {
        "fabricloader": ">=0.18.1",
        "minecraft": "1.21.11",
        "java": ">=21",
        "fabric-api": "*"
    }
}, indent=2))

write("src/main/resources/assets/visuals/lang/ru_ru.json", json.dumps({
    "key.visuals.open_menu": "Открыть меню Visuals"
}, ensure_ascii=False, indent=2))

write("src/main/resources/assets/visuals/lang/en_us.json", json.dumps({
    "key.visuals.open_menu": "Open Visuals Menu"
}, indent=2))

write("src/main/java/visuals/VisualsClient.java", r'''
package visuals;

import com.mojang.blaze3d.platform.InputConstants;
import net.fabricmc.api.ClientModInitializer;
import net.fabricmc.fabric.api.client.event.lifecycle.v1.ClientTickEvents;
import net.fabricmc.fabric.api.client.keybinding.v1.KeyBindingHelper;
import net.minecraft.client.KeyMapping;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import org.lwjgl.glfw.GLFW;

public class VisualsClient implements ClientModInitializer {

    static final String[] CATEGORIES = {
        "Combat", "Visuals", "HUD", "Player", "Misc"
    };

    static class Feature {
        String name;
        String description;
        String category;
        boolean enabled;

        Feature(String name, String description, String category) {
            this.name = name;
            this.description = description;
            this.category = category;
            this.enabled = false;
        }
    }

    static final Feature[] FEATURES = {
        new Feature("Zoom", "Приближение камеры", "Visuals"),
        new Feature("Block Overlay", "Информация о блоке", "Visuals"),
        new Feature("Animations", "Настройки анимации рук", "Visuals"),
        new Feature("Aspect Ratio", "Соотношение сторон", "Visuals"),
        new Feature("Hit Color", "Цвет попадания", "Visuals"),
        new Feature("China Hit", "Эффект критического удара", "Visuals"),
        new Feature("Render Tweaks", "Настройки отображения", "Visuals"),

        new Feature("Target ESP", "Подсветка цели", "Combat"),
        new Feature("Tracer Lines", "Линии к сущностям", "Combat"),
        new Feature("Hitbox Customizer", "Настройка хитбоксов", "Combat"),
        new Feature("Predictions", "Прогноз движения", "Combat"),
        new Feature("No Fluid Predictions", "Настройки прогнозов в жидкости", "Combat"),

        new Feature("Elytra Swap", "Смена элитр", "Player"),
        new Feature("Fast Swap", "Быстрое переключение", "Player"),
        new Feature("Item Swap", "Смена предметов", "Player"),
        new Feature("Item Scroller", "Прокрутка инвентаря", "Player"),
        new Feature("Healing Helper", "Подсказки лечения", "Player"),

        new Feature("Shulker Preview", "Предпросмотр шалкеров", "HUD"),
        new Feature("Pickup Log", "Лог подобранных предметов", "HUD"),
        new Feature("Key Strokes", "Список нажатых клавиш", "HUD"),

        new Feature("Sprint", "Помощник бега", "Misc")
    };

    static int selectedCategory = 0;
    static KeyMapping openMenu;

    @Override
    public void onInitializeClient() {
        openMenu = KeyBindingHelper.registerKeyBinding(
            new KeyMapping(
                "key.visuals.open_menu",
                InputConstants.Type.KEYSYM,
                GLFW.GLFW_KEY_RIGHT_SHIFT,
                new KeyMapping.Category(
                    ResourceLocation.fromNamespaceAndPath("visuals", "main")
                )
            )
        );

        ClientTickEvents.END_CLIENT_TICK.register(client -> {
            while (openMenu.consumeClick()) {
                if (client.screen == null) {
                    client.setScreen(new VisualsScreen());
                }
            }
        });
    }

    static class VisualsScreen extends Screen {

        int x;
        int y;
        final int widthPanel = 520;
        final int heightPanel = 340;

        VisualsScreen() {
            super(Component.literal("Visuals"));
        }

        @Override
        protected void init() {
            x = (width - widthPanel) / 2;
            y = (height - heightPanel) / 2;
        }

        @Override
        public void render(GuiGraphics g, int mouseX, int mouseY, float delta) {
            renderBackground(g, mouseX, mouseY, delta);

            g.fill(x, y, x + widthPanel, y + heightPanel, 0xF012151D);
            g.fill(x, y, x + widthPanel, y + 3, 0xFF9675FF);

            g.drawString(font, "VISUALS", x + 18, y + 16, 0xFFFFFFFF);
            g.drawString(font, "CLIENT MODIFICATION", x + 100, y + 17, 0xFF999FB0);

            g.fill(x + 12, y + 45, x + 128, y + heightPanel - 12, 0xFF191E29);

            for (int i = 0; i < CATEGORIES.length; i++) {
                int cy = y + 56 + i * 48;
                boolean selected = i == selectedCategory;

                if (selected) {
                    g.fill(x + 19, cy, x + 119, cy + 34, 0xFF393052);
                    g.fill(x + 19, cy, x + 22, cy + 34, 0xFF9675FF);
                }

                g.drawString(
                    font,
                    CATEGORIES[i],
                    x + 31,
                    cy + 12,
                    selected ? 0xFFFFFFFF : 0xFFADB5C3
                );
            }

            int row = 0;

            for (Feature f : FEATURES) {
                if (!f.category.equals(CATEGORIES[selectedCategory])) continue;

                int fy = y + 54 + row * 43;
                int left = x + 140;
                int right = x + widthPanel - 18;

                g.fill(left, fy, right, fy + 36, 0xFF202632);

                g.drawString(font, f.name, left + 12, fy + 7, 0xFFFFFFFF);
                g.drawString(font, f.description, left + 12, fy + 21, 0xFF929BAB);

                int toggle = f.enabled ? 0xFF8065E8 : 0xFF454B58;
                g.fill(right - 48, fy + 10, right - 12, fy + 26, toggle);

                int knob = f.enabled ? right - 25 : right - 45;
                g.fill(knob, fy + 12, knob + 12, fy + 24, 0xFFFFFFFF);

                row++;
            }

            g.drawString(
                font,
                "ЛКМ — включить  |  ПКМ — настройки (следующий этап)",
                x + 140,
                y + heightPanel - 22,
                0xFF929BAB
            );

            super.render(g, mouseX, mouseY, delta);
        }

        @Override
        public boolean mouseClicked(double mx, double my, int button) {
            for (int i = 0; i < CATEGORIES.length; i++) {
                int cy = y + 56 + i * 48;

                if (mx >= x + 19 && mx <= x + 119 &&
                    my >= cy && my <= cy + 34) {
                    selectedCategory = i;
                    return true;
                }
            }

            int row = 0;

            for (Feature f : FEATURES) {
                if (!f.category.equals(CATEGORIES[selectedCategory])) continue;

                int fy = y + 54 + row * 43;

                if (mx >= x + 140 && mx <= x + widthPanel - 18 &&
                    my >= fy && my <= fy + 36) {
                    if (button == 0) {
                        f.enabled = !f.enabled;
                    }
                    return true;
                }

                row++;
            }

            return super.mouseClicked(mx, my, button);
        }

        @Override
        public boolean isPauseScreen() {
            return false;
        }
    }
}
''')

print("Visuals project generated successfully!")
