# Kart-Engine v2.3
import math
import random

import pygame

from constants import (
    COLOR_ACCENT,
    COLOR_BG,
    COLOR_MUTED,
    COLOR_PANEL,
    COLOR_PANEL_BORDER,
    COLOR_TEXT,
    GameState,
    TILE_SIZE,
    VEHICLE_MODELS,
    WINDOW_HEIGHT,
    WINDOW_WIDTH,
)
from model.car import Car
from model.game_model import GameModel


TERRAIN_COLORS = {
    0: (68, 70, 83),       # bitume
    1: (151, 105, 61),     # terre
    2: (105, 188, 218),    # glace
    3: (48, 125, 78),      # herbe
    4: (18, 21, 33),       # vide
    5: (112, 119, 137),    # mur
}


class GameView:
    """Affiche les écrans du menu et l'état de la course."""

    def __init__(self, screen: pygame.Surface):
        self.screen = screen
        self.font = pygame.font.SysFont("Arial", 24)
        self.body_font = pygame.font.SysFont("Arial", 20)
        self.small_font = pygame.font.SysFont("Arial", 16)
        self.title_font = pygame.font.SysFont("Arial", 56, bold=True)
        self.section_font = pygame.font.SysFont("Arial", 36, bold=True)
        self.background = self._build_background()

    def _build_background(self) -> pygame.Surface:
        """Prépare une toile sombre avec étoiles et grille perspective."""
        background = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT))
        top = (13, 16, 36)
        bottom = (30, 12, 45)

        for y in range(WINDOW_HEIGHT):
            ratio = y / WINDOW_HEIGHT
            color = tuple(
                int(top[index] * (1 - ratio) + bottom[index] * ratio)
                for index in range(3)
            )
            pygame.draw.line(background, color, (0, y), (WINDOW_WIDTH, y))

        rng = random.Random(4471)
        for _ in range(88):
            x = rng.randrange(WINDOW_WIDTH)
            y = rng.randrange(25, WINDOW_HEIGHT)
            brightness = rng.randrange(75, 170)
            pygame.draw.circle(
                background,
                (brightness, brightness, min(255, brightness + 55)),
                (x, y),
                rng.choice((1, 1, 1, 2)),
            )

        horizon = 430
        grid_color = (64, 45, 99)
        for index in range(-9, 10):
            bottom_x = WINDOW_WIDTH // 2 + index * 90
            pygame.draw.line(
                background,
                grid_color,
                (WINDOW_WIDTH // 2, horizon),
                (bottom_x, WINDOW_HEIGHT),
                1,
            )

        for index in range(1, 9):
            y = horizon + int(index * index * 5)
            if y < WINDOW_HEIGHT:
                pygame.draw.line(background, grid_color, (0, y), (WINDOW_WIDTH, y), 1)

        pygame.draw.line(
            background, (108, 48, 151), (0, horizon), (WINDOW_WIDTH, horizon), 2
        )
        return background

    def draw(self, model: GameModel) -> None:
        self.screen.blit(self.background, (0, 0))
        self._draw_brand()

        if model.state == GameState.MENU:
            self._draw_menu()
        elif model.state == GameState.CIRCUIT_SELECT:
            self._draw_circuit_select(model)
        elif model.state == GameState.VEHICLE_SELECT:
            self._draw_vehicle_select(model)
        elif model.state == GameState.RACING:
            self._draw_racing(model)

        pygame.display.flip()

    def _draw_brand(self) -> None:
        pygame.draw.rect(self.screen, (16, 18, 39), (22, 18, 210, 42), border_radius=8)
        pygame.draw.rect(self.screen, (126, 54, 180), (22, 18, 4, 42), border_radius=2)

        brand = self.small_font.render("KART  /  ENGINE", True, (203, 195, 230))
        build = self.small_font.render("BUILD 4471", True, COLOR_MUTED)
        self.screen.blit(brand, (39, 23))
        self.screen.blit(build, (39, 42))

        pygame.draw.line(self.screen, (73, 52, 104), (250, 39), (WINDOW_WIDTH - 24, 39), 1)
        pygame.draw.circle(self.screen, (230, 73, 220), (WINDOW_WIDTH - 24, 39), 3)

    def _draw_centered(self, text: str, y: int, font, color=COLOR_TEXT) -> None:
        surface = font.render(text, True, color)
        self.screen.blit(surface, surface.get_rect(center=(WINDOW_WIDTH // 2, y)))

    def _draw_panel(self, rect: pygame.Rect, selected: bool = False) -> None:
        border = (226, 82, 222) if selected else (74, 61, 110)
        fill = (24, 23, 48) if selected else (20, 21, 43)
        pygame.draw.rect(self.screen, fill, rect, border_radius=14)
        pygame.draw.rect(
            self.screen, border, rect, 2 if selected else 1, border_radius=14
        )
        pygame.draw.line(
            self.screen,
            (133, 55, 169) if selected else (66, 54, 94),
            (rect.x + 18, rect.y + 2),
            (rect.right - 18, rect.y + 2),
            2,
        )

    def _draw_menu(self) -> None:
        # Titre avec un léger halo coloré.
        title = self.title_font.render("NOVA KART", True, COLOR_TEXT)
        halo = self.title_font.render("NOVA KART", True, (112, 44, 149))
        title_rect = title.get_rect(center=(WINDOW_WIDTH // 2, 158))
        halo_rect = halo.get_rect(center=(WINDOW_WIDTH // 2 + 2, 161))
        self.screen.blit(halo, halo_rect)
        self.screen.blit(title, title_rect)

        self._draw_centered(
            "COURSE FUTURISTE  •  ARCADE",
            211,
            self.body_font,
            (196, 171, 224),
        )

        # Carte de démarrage.
        panel = pygame.Rect(118, 294, 390, 246)
        self._draw_panel(panel, selected=True)
        self._draw_centered("PRÊT À ROULER ?", 346, self.section_font, COLOR_TEXT)
        self._draw_centered("Choisis ton circuit et ton bolide.", 394,
                            self.body_font, COLOR_MUTED)

        enter_rect = pygame.Rect(177, 430, 272, 60)
        pygame.draw.rect(self.screen, (119, 39, 149), enter_rect, border_radius=10)
        pygame.draw.rect(self.screen, (231, 94, 225), enter_rect, 2, border_radius=10)
        enter_text = self.font.render("ENTRÉE  POUR JOUER", True, COLOR_TEXT)
        self.screen.blit(enter_text, enter_text.get_rect(center=enter_rect.center))

        # Bolide vedette et anneaux lumineux.
        center = (733, 421)
        for radius, color, width in (
            (154, (62, 42, 94), 1),
            (128, (99, 46, 135), 2),
            (102, (62, 45, 102), 1),
        ):
            pygame.draw.ellipse(
                self.screen,
                color,
                (center[0] - radius, center[1] - radius, radius * 2, radius * 2),
                width,
            )
        car = Car(0, 0, 0, vehicle_model=0)
        hero = pygame.transform.scale(car.sprite, (160, 160))
        self.screen.blit(hero, hero.get_rect(center=center))

        self._draw_centered(
            "ÉCHAP  •  QUITTER",
            640,
            self.small_font,
            COLOR_MUTED,
        )
        self._draw_centered(
            "EN COURSE : flèches directionnelles",
            681,
            self.small_font,
            (145, 141, 174),
        )

    def _draw_circuit_select(self, model: GameModel) -> None:
        circuit = model.selected_circuit
        self._draw_centered("CHOIX DU CIRCUIT", 112, self.title_font, COLOR_TEXT)
        self._draw_centered(
            "SÉLECTIONNE LE TRACÉ DE TA COURSE",
            163,
            self.small_font,
            (196, 171, 224),
        )

        map_panel = pygame.Rect(134, 220, 280, 248)
        info_panel = pygame.Rect(468, 220, 422, 248)
        self._draw_panel(map_panel, selected=True)
        self._draw_panel(info_panel)

        self._draw_track_preview(circuit.grid, map_panel.x + 28, map_panel.y + 39, 14)

        index = model.selected_circuit_index + 1
        counter = self.small_font.render(
            f"CIRCUIT  {index:02d} / {len(model.circuits):02d}",
            True,
            (175, 161, 206),
        )
        self.screen.blit(counter, (info_panel.x + 32, info_panel.y + 33))

        name = self.section_font.render(circuit.name, True, COLOR_ACCENT)
        self.screen.blit(name, (info_panel.x + 32, info_panel.y + 78))

        descriptions = (
            "Un anneau rapide bordé de verdure.",
            "Une piste chaude avec quelques plaques glacées.",
            "Un tracé polaire où l'adhérence change.",
        )
        description = descriptions[model.selected_circuit_index]
        self.screen.blit(
            self.body_font.render(description, True, COLOR_TEXT),
            (info_panel.x + 32, info_panel.y + 135),
        )

        pygame.draw.line(
            self.screen,
            (66, 54, 94),
            (info_panel.x + 32, info_panel.y + 174),
            (info_panel.right - 32, info_panel.y + 174),
            1,
        )
        self.screen.blit(
            self.small_font.render("16 COLONNES  •  12 LIGNES", True, COLOR_MUTED),
            (info_panel.x + 32, info_panel.y + 194),
        )

        left = self.font.render("◀", True, COLOR_ACCENT)
        right = self.font.render("▶", True, COLOR_ACCENT)
        self.screen.blit(left, (map_panel.x - 42, map_panel.centery - 14))
        self.screen.blit(right, (map_panel.right + 18, map_panel.centery - 14))

        self._draw_centered(
            "← / → OU ↑ / ↓  POUR CHANGER",
            547,
            self.body_font,
            COLOR_ACCENT,
        )
        self._draw_centered(
            "ENTRÉE : VALIDER  •  ÉCHAP : RETOUR",
            602,
            self.small_font,
            COLOR_MUTED,
        )

    def _draw_track_preview(self, grid, x: int, y: int, cell_size: int) -> None:
        for row in range(grid.shape[0]):
            for col in range(grid.shape[1]):
                value = int(grid[row, col])
                color = TERRAIN_COLORS.get(value, COLOR_BG)
                rect = pygame.Rect(
                    x + col * cell_size,
                    y + row * cell_size,
                    cell_size,
                    cell_size,
                )
                pygame.draw.rect(self.screen, color, rect)
                pygame.draw.rect(self.screen, (30, 34, 45), rect, 1)

    def _draw_vehicle_select(self, model: GameModel) -> None:
        self._draw_centered("CHOIX DU VÉHICULE", 108, self.title_font, COLOR_TEXT)
        self._draw_centered(
            "QUATRE MODÈLES  •  QUATRE FAÇONS DE CONDUIRE",
            160,
            self.small_font,
            (196, 171, 224),
        )

        card_width = 214
        card_height = 405
        gap = 16
        first_x = (WINDOW_WIDTH - (4 * card_width + 3 * gap)) // 2

        for index, vehicle in enumerate(VEHICLE_MODELS):
            x = first_x + index * (card_width + gap)
            rect = pygame.Rect(x, 194, card_width, card_height)
            selected = index == model.selected_vehicle_index
            self._draw_panel(rect, selected)

            label = self.small_font.render(f"MODÈLE 0{index + 1}", True, COLOR_MUTED)
            self.screen.blit(label, label.get_rect(center=(rect.centerx, rect.y + 28)))

            car = Car(0, 0, 0, vehicle_model=index)
            preview = pygame.transform.scale(car.sprite, (112, 112))
            preview_rect = preview.get_rect(center=(rect.centerx, rect.y + 123))
            self.screen.blit(preview, preview_rect)

            name_surface = self.font.render(
                vehicle["name"], True, COLOR_ACCENT if selected else COLOR_TEXT
            )
            self.screen.blit(
                name_surface,
                name_surface.get_rect(center=(rect.centerx, rect.y + 211)),
            )

            description = self.small_font.render(
                vehicle["description"], True, COLOR_MUTED
            )
            self.screen.blit(
                description,
                description.get_rect(center=(rect.centerx, rect.y + 245)),
            )

            self._draw_stat(
                "ACCÉLÉRATION",
                vehicle["acceleration"],
                rect.x + 28,
                rect.y + 286,
            )
            self._draw_stat(
                "MANIABILITÉ",
                vehicle["handling"],
                rect.x + 28,
                rect.y + 344,
            )

        self._draw_centered(
            "← / →  POUR CHOISIR",
            630,
            self.body_font,
            COLOR_ACCENT,
        )
        self._draw_centered(
            "ENTRÉE : LANCER LA COURSE  •  ÉCHAP : RETOUR",
            679,
            self.small_font,
            COLOR_MUTED,
        )

    def _draw_stat(self, label: str, value: float, x: int, y: int) -> None:
        label_surface = self.small_font.render(label, True, COLOR_MUTED)
        value_surface = self.small_font.render(f"×{value:.2f}", True, COLOR_TEXT)
        self.screen.blit(label_surface, (x, y))
        self.screen.blit(value_surface, (x + 124, y))

        bar = pygame.Rect(x, y + 23, 158, 7)
        pygame.draw.rect(self.screen, (45, 43, 65), bar, border_radius=3)
        fill_width = int(bar.width * min(value / 1.25, 1))
        if fill_width:
            fill = pygame.Rect(bar.x, bar.y, fill_width, bar.height)
            pygame.draw.rect(self.screen, (226, 76, 214), fill, border_radius=3)

    def _draw_racing(self, model: GameModel) -> None:
        if model.circuit is None:
            return

        self._draw_track(model.circuit.grid)

        for car in model.cars:
            sprite, rect = car.get_rotated_sprite()
            self.screen.blit(sprite, rect)

        vehicle_name = model.selected_vehicle["name"]
        circuit_name = model.circuit.name
        hud = pygame.Rect(16, 74, 360, 72)
        self._draw_panel(hud)
        label = self.small_font.render(
            f"{circuit_name}  •  {vehicle_name}", True, COLOR_TEXT
        )
        self.screen.blit(label, (hud.x + 16, hud.y + 14))
        hint = self.small_font.render("ÉCHAP : revenir au menu", True, COLOR_MUTED)
        self.screen.blit(hint, (hud.x + 16, hud.y + 42))

    def _draw_track(self, grid) -> None:
        for row in range(grid.shape[0]):
            for col in range(grid.shape[1]):
                value = int(grid[row, col])
                color = TERRAIN_COLORS.get(value, COLOR_BG)
                rect = pygame.Rect(
                    col * TILE_SIZE,
                    row * TILE_SIZE,
                    TILE_SIZE,
                    TILE_SIZE,
                )
                pygame.draw.rect(self.screen, color, rect)
                pygame.draw.rect(self.screen, (35, 38, 48), rect, 1)
