from pathlib import Path
import json
import textwrap

ROOT = Path(".")
JAVA = ROOT / "src/main/java/visuals/VisualsClient.java"

def write(path, content):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(textwrap.dedent(content).lstrip(), encoding="utf-8")
    print(f"created: {path}")

write("settings.gradle", """
    pluginManagement {
        repositories {
            maven { url = 'https://maven.fabricmc.net/' }
            gradlePluginPortal()
            mavenCentral()
        }
    }
    dependencyResolutionManagement {
        repositoriesMode.set(RepositoriesMode.FAIL_ON_PROJECT_REPOS)
        repositories {
            maven { url = 'https://maven.fabricmc.net/' }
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
        withSourcesJar()
    }

    tasks.withType(JavaCompile).configureEach {
        options.release = 21
        options.encoding = 'UTF-8'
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
    "description": "Client-side visual customization mod.",
    "environment": "client",
    "entrypoints": {"client": ["visuals.VisualsClient"]},
    "depends": {
        "fabricloader": ">=0.18.1",
        "minecraft": "1.21.11",
        "java": ">=21",
        "fabric-api": "*"
    }
}, ensure_ascii=False, indent=2))

write("src/main/java/visuals/VisualsClient.java", r"""
    package visuals;

    import com.mojang.blaze3d.platform.InputConstants;
    import net.fabricmc.api.ClientModInitializer;
    import net.fabricmc.fabric.api.client.event.lifecycle.v1.ClientTickEvents;
    import net.fabricmc.fabric.api.client.keybinding.v1.KeyBindingHelper;
    import net.minecraft.client.KeyMapping;
    import net.minecraft.client.Minecraft;
    import net.minecraft.client.gui.GuiGraphics;
    import net.minecraft.client.gui.screens.Screen;
    import net.minecraft.network.chat.Component;
    import net.minecraft.resources.ResourceLocation;
    import org.lwjgl.glfw.GLFW;

    public final class VisualsClient implements ClientModInitializer {
        private static final String[] CATEGORIES = {
            "Combat", "Visuals", "HUD", "Player", "Misc"
        };

        private static final Feature[] FEATURES = {
            new Feature("Zoom", "Приближение камеры", "Visuals", false),
            new Feature("Block Overlay", "Информация о блоке под прицелом", "Visuals", true),
            new Feature("Animations", "Настройки анимации рук", "Visuals", false),
            new Feature("Aspect Ratio", "Настройка соотношения сторон", "Visuals", false),
            new Feature("Hit Color", "Цветовая индикация попадания", "Visuals", false),
            new Feature("China Hit", "Альтернативный эффект критического удара", "Visuals", false),
            new Feature("Render Tweaks", "Дополнительные параметры отображения", "Visuals", false),
            new Feature("Target ESP", "Подсветка выбранной цели", "Combat", false),
            new Feature("Tracer Lines", "Линии к сущностям", "Combat", false),
            new Feature("Hitbox Customizer", "Настройка отображения хитбоксов", "Combat", false),
            new Feature("Predictions", "Визуальная оценка движения цели", "Combat", false),
            new Feature("No Fluid Predictions", "Отключение прогнозных эффектов в жидкости", "Combat", false),
            new Feature("Elytra Swap", "Быстрая смена элитр", "Player", false),
            new Feature("Fast Swap", "Быстрое переключение предметов", "Player", false),
            new Feature("Item Swap", "Настраиваемая смена предметов", "Player", false),
            new Feature("Item Scroller", "Удобная прокрутка инвентаря", "Player", false),
            new Feature("Healing Helper", "Подсказки по лечебным предметам", "Player", false),
            new Feature("Shulker Preview", "Предпросмотр шалкеров", "HUD", false),
            new Feature("Pickup Log", "Список подобранных предметов", "HUD", false),
            new Feature("Key Strokes", "Отображение нажатых клавиш", "HUD", false),
            new Feature("Sprint", "Помощник переключения бега", "Misc", false)
        };

        private static KeyMapping openMenuKey;
        private static int selectedCategory = 0;

        @Override
        public void onInitializeClient() {
            KeyMapping.Category category = new KeyMapping.Category(
                ResourceLocation.fromNamespaceAndPath("visuals", "main")
            );

            openMenuKey = KeyBindingHelper.registerKeyBinding(new KeyMapping(
                "key.visuals.open_menu",
                InputConstants.Type.KEYSYM,
                GLFW.GLFW_KEY_RIGHT_SHIFT,
                category
            ));

            ClientTickEvents.END_CLIENT_TICK.register(client -> {
                while (openMenuKey.consumeClick()) {
                    if (client.screen == null) {
                        client.setScreen(new VisualsScreen());
                    }
                }
            });
        }

        private static final class Feature {
            final String name;
            final String description;
            final String category;
            boolean enabled;

            Feature(String name, String description, String category, boolean enabled) {
                this.name = name;
                this.description = description;
                this.category = category;
                this.enabled = enabled;
            }
        }

        private static final class VisualsScreen extends Screen {
            private static final int PANEL_W = 520;
            private static final int PANEL_H = 330;
            private int panelX;
            private int panelY;
            private int hoveredFeature = -1;

            VisualsScreen() {
                super(Component.literal("Visuals"));
            }

            @Override
            protected void init() {
                panelX = (this.width - PANEL_W) / 2;
                panelY = (this.height - PANEL_H) / 2;
            }

            @Override
            public void render(GuiGraphics g, int mouseX, int mouseY, float delta) {
                renderBackground(g, mouseX, mouseY, delta);

                // Main panel and header
                g.fill(panelX, panelY, panelX + PANEL_W, panelY + PANEL_H, 0xF012151D);
                g.fill(panelX, panelY, panelX + PANEL_W, panelY + 3, 0xFF8B6CFF);
                g.fill(panelX + 12, panelY + 42, panelX + 126, panelY + PANEL_H - 12, 0xFF191E29);
                g.drawString(this.font, "VISUALS", panelX + 18, panelY + 15, 0xFFFFFFFF, false);
                g.drawString(this.font, "CLIENT SETTINGS", panelX + 92, panelY + 17, 0xFF9AA4B5, false);
                g.drawString(this.font, "Right Shift  •  close with ESC", panelX + 320, panelY + 17, 0xFF7E8797, false);

                // Category navigation
                for (int i = 0; i < CATEGORIES.length; i++) {
                    int y = panelY + 54 + i * 43;
                    boolean active = i == selectedCategory;
                    int color = active ? 0xFF393052 : 0x00191919;
                    g.fill(panelX + 20, y, panelX + 118, y + 32, color);
                    if (active) g.fill(panelX + 20, y, panelX + 23, y + 32, 0xFF9A7BFF);
                    g.drawString(this.font, CATEGORIES[i], panelX + 31, y + 12,
                        active ? 0xFFFFFFFF : 0xFFADB5C3, false);
                }

                // Feature list
                int rowY = panelY + 54;
                int visibleIndex = 0;
                hoveredFeature = -1;
                for (int i = 0; i < FEATURES.length; i++) {
                    Feature f = FEATURES[i];
                    if (!f.category.equals(CATEGORIES[selectedCategory])) continue;

                    int y = rowY + visibleIndex * 43;
                    int x1 = panelX + 140;
                    int x2 = panelX + PANEL_W - 18;
                    boolean hover = mouseX >= x1 && mouseX <= x2 && mouseY >= y && mouseY <= y + 36;
                    if (hover) hoveredFeature = i;

                    g.fill(x1, y, x2, y + 36, hover ? 0xFF252B39 : 0xFF1D222D);
                    g.drawString(this.font, f.name, x1 + 12, y + 7, 0xFFF0F2F8, false);
                    g.drawString(this.font, f.description, x1 + 12, y + 21, 0xFF929BAB, false);

                    int toggleColor = f.enabled ? 0xFF8065E8 : 0xFF454B58;
                    g.fill(x2 - 48, y + 10, x2 - 12, y + 26, toggleColor);
                    int knobX = f.enabled ? x2 - 25 : x2 - 45;
                    g.fill(knobX, y + 12, knobX + 12, y + 24, 0xFFFFFFFF);
                    visibleIndex++;
                }

                if (visibleIndex == 0) {
                    g.drawString(this.font, "Нет функций в этой категории", panelX + 154,
                        panelY + 72, 0xFF9AA4B5, false);
                }

                g.drawString(this.font, "ПКМ по функции — параметры (будут добавляться)", panelX + 140,
                    panelY + PANEL_H - 25, 0xFF737D8E, false);
                super.render(g, mouseX, mouseY, delta);
            }

            @Override
            public boolean mouseClicked(double mouseX, double mouseY, int button) {
                for (int i = 0; i < CATEGORIES.length; i++) {
                    int y = panelY + 54 + i * 43;
                    if (mouseX >= panelX + 20 && mouseX <= panelX + 118
                        && mouseY >= y && mouseY <= y + 32) {
                        selectedCategory = i;
                        return true;
                    }
                }

                int rowY = panelY + 54;
                int visibleIndex = 0;
                for (Feature f : FEATURES) {
                    if (!f.category.equals(CATEGORIES[selectedCategory])) continue;
                    int y = rowY + visibleIndex * 43;
                    if (mouseX >= panelX + 140 && mouseX <= panelX + PANEL_W - 18
                        && mouseY >= y && mouseY <= y + 36) {
                        if (button == 0) {
                            f.enabled = !f.enabled;
                        } else if (button == 1) {
                            // Settings panel will be added in the next development pass.
                        }
                        return true;
                    }
                    visibleIndex++;
                }
                return super.mouseClicked(mouseX, mouseY, button);
            }

            @Override
            public boolean isPauseScreen() {
                return false;
            }
        }
    }
""")

write("src/main/resources/assets/visuals/lang/en_us.json", json.dumps({
    "key.visuals.open_menu": "Open Visuals Menu"
}, indent=2))

write("src/main/resources/assets/visuals/lang/ru_ru.json", json.dumps({
    "key.visuals.open_menu": "Открыть меню Visuals"
}, ensure_ascii=False, indent=2))

print("Visuals source project generated.")
