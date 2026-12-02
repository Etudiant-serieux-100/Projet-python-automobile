from pathlib import Path
import numpy as np
import pygame

from constants import (
    COLOR_ACCENT,
    COLOR_BG,
    COLOR_PANEL,
    COLOR_PANEL_BORDER,
    COLOR_TEXT,
    GameState,
    WINDOW_HEIGHT,
    WINDOW_WIDTH,
)
from model.game_model import GameModel


TERRAIN_FILES: dict[int, str] = {
    0: "BITUME.png",
    1: "TERRE.png",
    2: "GLACE.png",
    3: "HERBE.png",
    4: "VIDE.png",
    5: "MUR.png",
}


class GameView:

    def __init__(
        self,
        screen: pygame.Surface,
        stages_dir: str | Path = Path("marioo_kart") / "view" / "graphics" / "Stages",
    ):
        self.screen = screen
        self.font = pygame.font.SysFont("Arial", 24)
        self.stages_dir = Path(stages_dir)
        # Cache : clé = (level, grid_shape), valeur = surface Pygame composée
        self._stage_cache: dict[tuple[int, tuple[int, int]], pygame.Surface] = {}

    def clear_cache(self) -> None:
        """Vide le cache des surfaces de circuits générées."""
        self._stage_cache.clear()


    def _charger_texture_rgb(
        self, chemin: Path, hauteur: int, largeur: int
    ) -> np.ndarray:
        """Charge une image, l'adapte à (hauteur, largeur) et renvoie un tableau (H, W, 3)."""
        if not chemin.exists():
            raise FileNotFoundError(f"Texture de terrain introuvable : {chemin}")

        surf = pygame.image.load(str(chemin)).convert()
        if surf.get_width() != largeur or surf.get_height() != hauteur:
            surf = pygame.transform.smoothscale(surf, (largeur, hauteur))

        # pygame.surfarray.array3d renvoie (W, H, 3) -> transposé en (H, W, 3)
        return np.transpose(pygame.surfarray.array3d(surf), (1, 0, 2)).astype(np.uint8)

    def _construire_surface_stage(self, stage: int, grid: np.ndarray) -> pygame.Surface:
        """Compose la surface complète du circuit à partir de la grille 2D et des 6 textures."""
        if grid.ndim != 2:
            raise ValueError(f"grid doit être un tableau 2D, reçu {grid.ndim}D.")

        hauteur, largeur = grid.shape
        stage_folder = self.stages_dir / f"Stage{stage}"
        resultat = np.zeros((hauteur, largeur, 3), dtype=np.uint8)

        for code, filename in TERRAIN_FILES.items():
            masque = grid == code
            if not np.any(masque):
                continue
            texture_rgb = self._charger_texture_rgb(
                stage_folder / filename, hauteur=hauteur, largeur=largeur
            )
            resultat[masque] = texture_rgb[masque]

        surface_rgb = np.transpose(resultat, (1, 0, 2))
        return pygame.surfarray.make_surface(surface_rgb).convert()

    def _get_circuit_surface(self, model: GameModel) -> pygame.Surface | None:
        if model.circuit is None or model.circuit.grid is None:
            return None

        grid = model.circuit.grid
        level = getattr(model, "level", 11)
        stage = level // 10
        cache_key = (level, grid.shape)

        if cache_key not in self._stage_cache:
            self._stage_cache[cache_key] = self._construire_surface_stage(stage, grid)

        return self._stage_cache[cache_key]

    def draw(self, model: GameModel) -> None:
        self.screen.fill(COLOR_BG)
        if model.state == GameState.MENU:
            self._draw_menu(model)
        elif model.state == GameState.RACING:
            self._draw_racing(model)
        pygame.display.flip()

    def _draw_menu(self, model: GameModel) -> None:
        cx = WINDOW_WIDTH // 2

        title_surf = self.font.render("Jeu de course 2D", True, COLOR_ACCENT)
        self.screen.blit(title_surf, title_surf.get_rect(center=(cx, 160)))

        options = [("JOUER (Enter)", GameState.RACING), ("QUITTER (Escape)", None)]
        for i, (label, _) in enumerate(options):
            y = 320 + i * 80
            rect = pygame.Rect(cx - 140, y - 25, 280, 50)
            pygame.draw.rect(self.screen, COLOR_PANEL, rect, border_radius=8)
            pygame.draw.rect(
                self.screen, COLOR_PANEL_BORDER, rect, 2, border_radius=8
            )
            text_surf = self.font.render(
                label, True, COLOR_ACCENT if i == 0 else COLOR_TEXT
            )
            self.screen.blit(text_surf, text_surf.get_rect(center=rect.center))

    def _draw_racing(self, model: GameModel) -> None:
        if model.circuit is None or model.circuit.grid is None:
            return

        circuit_surf = self._get_circuit_surface(model)
        if circuit_surf is not None:
            self.screen.blit(circuit_surf, (0, 0))

        grid = model.circuit.grid
        rows, cols = grid.shape

        for idx, car in enumerate(model.cars):
            if idx == 0:
                r = max(0, min(int(car.y), rows - 1))
                c = max(0, min(int(car.x), cols - 1))
                terrain_val = grid[r][c]
                texte_surface = self.font.render(
                    f" {car.x:.1f} , {car.y:.1f}, {car.speed:.2f} , {terrain_val}",
                    True,
                    (255, 255, 255),
                )
                self.screen.blit(texte_surface, (20, 20))

            surf, rect = car.get_rotated_sprite()
            self.screen.blit(surf, rect)
