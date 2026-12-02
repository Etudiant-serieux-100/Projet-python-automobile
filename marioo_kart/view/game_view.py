from pathlib import Path
import numpy as np
import pygame
from PIL import Image, ImageSequence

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
    0: "BITUME",
    1: "TERRE",
    2: "GLACE",
    3: "HERBE",
    4: "VIDE",
    5: "MUR",
}


def ajuster_texture_a_grille(
    motif_rgb: np.ndarray, hauteur: int, largeur: int
) -> np.ndarray:
    """
    Répète ou découpe un tableau RGB (h_mot, w_mot, 3) pour couvrir
    exactement (hauteur, largeur, 3) sans redimensionnement.
    """
    h_mot, w_mot, _ = motif_rgb.shape
    if h_mot <= 0 or w_mot <= 0:
        raise ValueError("Dimensions de texture invalides.")

    rep_y = (hauteur + h_mot - 1) // h_mot
    rep_x = (largeur + w_mot - 1) // w_mot
    carrelage = np.tile(motif_rgb, (rep_y, rep_x, 1))
    return carrelage[:hauteur, :largeur, :].astype(np.uint8, copy=False)


def charger_frames_gif_rgb(
    chemin: Path, hauteur: int, largeur: int
) -> list[np.ndarray]:
    """Charge toutes les frames d'un GIF et les adapte à la grille par répétition/découpe."""
    if not chemin.exists():
        raise FileNotFoundError(f"GIF introuvable : {chemin}")

    frames_rgb: list[np.ndarray] = []
    with Image.open(chemin) as gif:
        for frame in ImageSequence.Iterator(gif):
            frame_rgb = np.asarray(frame.convert("RGB"), dtype=np.uint8)
            frames_rgb.append(ajuster_texture_a_grille(frame_rgb, hauteur, largeur))

    return (
        frames_rgb
        if frames_rgb
        else [np.zeros((hauteur, largeur, 3), dtype=np.uint8)]
    )


class GameView:

    def __init__(
        self,
        screen: pygame.Surface,
        stages_dir: str | Path = Path("marioo_kart") / "view" / "Stages",
        gif_frame_ms: int = 120,
    ):
        self.screen = screen
        self.font = pygame.font.SysFont("Arial", 24)
        self.stages_dir = Path(stages_dir)
        self.gif_frame_ms = gif_frame_ms
        # Cache : clé = (level, grid_shape), valeur = liste de surfaces (1 si statique, N si GIF)
        self._stage_cache: dict[tuple[int, tuple[int, int]], list[pygame.Surface]] = {}

    def clear_cache(self) -> None:
        """Vide le cache des surfaces de circuits générées."""
        self._stage_cache.clear()

    def _charger_texture_rgb(
        self, chemin: Path, hauteur: int, largeur: int
    ) -> np.ndarray:
        """Charge une image et l'adapte à (hauteur, largeur) par répétition/découpe."""
        if not chemin.exists():
            raise FileNotFoundError(f"Texture de terrain introuvable : {chemin}")

        surf = pygame.image.load(str(chemin)).convert()
        # pygame.surfarray.array3d renvoie (W, H, 3) -> transposé en (H, W, 3)
        motif_rgb = np.transpose(pygame.surfarray.array3d(surf), (1, 0, 2)).astype(
            np.uint8
        )
        return ajuster_texture_a_grille(motif_rgb, hauteur, largeur)

    def _construire_frames_stage(
        self, stage: int, grid: np.ndarray
    ) -> list[pygame.Surface]:
        if grid.ndim != 2:
            raise ValueError(f"grid doit être un tableau 2D, reçu {grid.ndim}D.")

        hauteur, largeur = grid.shape
        stage_folder = self.stages_dir / f"Stage{stage}"

        textures_par_code: dict[int, list[np.ndarray]] = {}
        for code, nom_base in TERRAIN_FILES.items():
            if not np.any(grid == code):
                continue
            gif_path = stage_folder / f"{nom_base}.gif"
            png_path = stage_folder / f"{nom_base}.png"
            if gif_path.exists():
                textures_par_code[code] = charger_frames_gif_rgb(
                    gif_path, hauteur=hauteur, largeur=largeur
                )
            elif png_path.exists():
                textures_par_code[code] = [
                    self._charger_texture_rgb(
                        png_path, hauteur=hauteur, largeur=largeur
                    )
                ]

        if not textures_par_code:
            return [pygame.Surface((largeur, hauteur)).convert()]

        nb_frames = max(len(frames) for frames in textures_par_code.values())
        surfaces_animees: list[pygame.Surface] = []

        for f_idx in range(nb_frames):
            resultat = np.zeros((hauteur, largeur, 3), dtype=np.uint8)
            for code, frames in textures_par_code.items():
                masque = grid == code
                frame_rgb = frames[f_idx % len(frames)]
                resultat[masque] = frame_rgb[masque]

            surface_rgb = np.transpose(resultat, (1, 0, 2))
            surfaces_animees.append(
                pygame.surfarray.make_surface(surface_rgb).convert()
            )

        return surfaces_animees

    def _get_circuit_surface(self, model: GameModel) -> pygame.Surface | None:
        if model.circuit is None or model.circuit.grid is None:
            return None

        grid = model.circuit.grid
        level = getattr(model, "level", 11)
        stage = level // 10
        cache_key = (level, grid.shape)

        if cache_key not in self._stage_cache:
            self._stage_cache[cache_key] = self._construire_frames_stage(stage, grid)

        frames = self._stage_cache[cache_key]
        if len(frames) == 1:
            return frames[0]

        frame_index = (pygame.time.get_ticks() // self.gif_frame_ms) % len(frames)
        return frames[frame_index]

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
from pathlib import Path
import numpy as np
import pygame
from PIL import Image, ImageSequence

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
    0: "BITUME",
    1: "TERRE",
    2: "GLACE",
    3: "HERBE",
    4: "VIDE",
    5: "MUR",
}


def ajuster_texture_a_grille(
    motif_rgb: np.ndarray, hauteur: int, largeur: int
) -> np.ndarray:
    """
    Répète ou découpe un tableau RGB (h_mot, w_mot, 3) pour couvrir
    exactement (hauteur, largeur, 3) sans redimensionnement.
    """
    h_mot, w_mot, _ = motif_rgb.shape
    if h_mot <= 0 or w_mot <= 0:
        raise ValueError("Dimensions de texture invalides.")

    rep_y = (hauteur + h_mot - 1) // h_mot
    rep_x = (largeur + w_mot - 1) // w_mot
    carrelage = np.tile(motif_rgb, (rep_y, rep_x, 1))
    return carrelage[:hauteur, :largeur, :].astype(np.uint8, copy=False)


def charger_frames_gif_rgb(
    chemin: Path, hauteur: int, largeur: int
) -> list[np.ndarray]:
    """Charge toutes les frames d'un GIF et les adapte à la grille par répétition/découpe."""
    if not chemin.exists():
        raise FileNotFoundError(f"GIF introuvable : {chemin}")

    frames_rgb: list[np.ndarray] = []
    with Image.open(chemin) as gif:
        for frame in ImageSequence.Iterator(gif):
            frame_rgb = np.asarray(frame.convert("RGB"), dtype=np.uint8)
            frames_rgb.append(ajuster_texture_a_grille(frame_rgb, hauteur, largeur))

    return (
        frames_rgb
        if frames_rgb
        else [np.zeros((hauteur, largeur, 3), dtype=np.uint8)]
    )


class GameView:

    def __init__(
        self,
        screen: pygame.Surface,
        stages_dir: str | Path = Path("marioo_kart") / "view" / "graphics" / "Stages",
        gif_frame_ms: int = 120,
    ):
        self.screen = screen
        self.font = pygame.font.SysFont("Arial", 24)
        self.stages_dir = Path(stages_dir)
        self.gif_frame_ms = gif_frame_ms
        # Cache : clé = (level, grid_shape), valeur = liste de surfaces (1 si statique, N si GIF)
        self._stage_cache: dict[tuple[int, tuple[int, int]], list[pygame.Surface]] = {}

    def clear_cache(self) -> None:
        """Vide le cache des surfaces de circuits générées."""
        self._stage_cache.clear()

    def _charger_texture_rgb(
        self, chemin: Path, hauteur: int, largeur: int
    ) -> np.ndarray:
        """Charge une image et l'adapte à (hauteur, largeur) par répétition/découpe."""
        if not chemin.exists():
            raise FileNotFoundError(f"Texture de terrain introuvable : {chemin}")

        surf = pygame.image.load(str(chemin)).convert()
        # pygame.surfarray.array3d renvoie (W, H, 3) -> transposé en (H, W, 3)
        motif_rgb = np.transpose(pygame.surfarray.array3d(surf), (1, 0, 2)).astype(
            np.uint8
        )
        return ajuster_texture_a_grille(motif_rgb, hauteur, largeur)

    def _construire_frames_stage(
        self, stage: int, grid: np.ndarray
    ) -> list[pygame.Surface]:
        if grid.ndim != 2:
            raise ValueError(f"grid doit être un tableau 2D, reçu {grid.ndim}D.")

        hauteur, largeur = grid.shape
        stage_folder = self.stages_dir / f"Stage{stage}"

        textures_par_code: dict[int, list[np.ndarray]] = {}
        for code, nom_base in TERRAIN_FILES.items():
            if not np.any(grid == code):
                continue
            gif_path = stage_folder / f"{nom_base}.gif"
            png_path = stage_folder / f"{nom_base}.png"
            if gif_path.exists():
                textures_par_code[code] = charger_frames_gif_rgb(
                    gif_path, hauteur=hauteur, largeur=largeur
                )
            elif png_path.exists():
                textures_par_code[code] = [
                    self._charger_texture_rgb(
                        png_path, hauteur=hauteur, largeur=largeur
                    )
                ]

        if not textures_par_code:
            return [pygame.Surface((largeur, hauteur)).convert()]

        nb_frames = max(len(frames) for frames in textures_par_code.values())
        surfaces_animees: list[pygame.Surface] = []

        for f_idx in range(nb_frames):
            resultat = np.zeros((hauteur, largeur, 3), dtype=np.uint8)
            for code, frames in textures_par_code.items():
                masque = grid == code
                frame_rgb = frames[f_idx % len(frames)]
                resultat[masque] = frame_rgb[masque]

            surface_rgb = np.transpose(resultat, (1, 0, 2))
            surfaces_animees.append(
                pygame.surfarray.make_surface(surface_rgb).convert()
            )

        return surfaces_animees

    def _get_circuit_surface(self, model: GameModel) -> pygame.Surface | None:
        if model.circuit is None or model.circuit.grid is None:
            return None

        grid = model.circuit.grid
        level = getattr(model, "level", 11)
        stage = level // 10
        cache_key = (level, grid.shape)

        if cache_key not in self._stage_cache:
            self._stage_cache[cache_key] = self._construire_frames_stage(stage, grid)

        frames = self._stage_cache[cache_key]
        if len(frames) == 1:
            return frames[0]

        frame_index = (pygame.time.get_ticks() // self.gif_frame_ms) % len(frames)
        return frames[frame_index]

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
