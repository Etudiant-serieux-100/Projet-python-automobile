from pathlib import Path
from constants import CAR_WIDTH, CAR_HEIGHT
import numpy as np
import pygame
from PIL import Image, ImageSequence

try:
    from scipy.ndimage import gaussian_filter
except ImportError:  # Repli léger si scipy n'est pas installé
    gaussian_filter = None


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
        car_sprites_dir: str | Path = Path("marioo_kart") / "view" / "graphics" / "car_sprites",
        gif_frame_ms: int = 120,
    ):
        self.screen = screen
        self.font = pygame.font.SysFont("Arial", 24)
        self.stages_dir = Path(stages_dir)
        self.car_sprites_dir = Path(car_sprites_dir)
        self.gif_frame_ms = gif_frame_ms
        self._stage_cache: dict[tuple[int, tuple[int, int]], list[pygame.Surface]] = {}
        self._car_sprite_cache: dict[int, pygame.Surface] = {}

    def _fallback_car_sprite(self) -> pygame.Surface:
        surf = pygame.Surface((CAR_WIDTH, CAR_HEIGHT), pygame.SRCALPHA)
        pygame.draw.rect(
            surf, (255, 0, 0), (0, 0, CAR_WIDTH, CAR_HEIGHT), border_radius=5
        )
        return surf

    def _get_car_sprite(self, numero_sprite: int) -> pygame.Surface:
        if numero_sprite in self._car_sprite_cache:
            return self._car_sprite_cache[numero_sprite]

        # Recherche du fichier sprite(numero) avec extensions courantes
        for ext in (".png", ".jpg", ".jpeg"):
            chemin = self.car_sprites_dir / f"sprite{numero_sprite}{ext}"
            if chemin.exists():
                surf = pygame.image.load(str(chemin)).convert_alpha()
                if surf.get_width() != CAR_WIDTH or surf.get_height() != CAR_HEIGHT:
                    surf = pygame.transform.smoothscale(surf, (CAR_WIDTH, CAR_HEIGHT))
                self._car_sprite_cache[numero_sprite] = surf
                return surf

        fallback = self._fallback_car_sprite()
        self._car_sprite_cache[numero_sprite] = fallback
        return fallback
    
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
    
    def _lisser_masque(self, masque_bool: np.ndarray, transition_px: float) -> np.ndarray:
        """Convertit un masque booléen en poids flottant adouci aux frontières."""
        poids = masque_bool.astype(np.float32)
        if transition_px <= 0.0:
            return poids

        if gaussian_filter is not None:
            return gaussian_filter(poids, sigma=transition_px, mode="nearest")

        # Repli par boîte moyenne itérative si scipy est absent
        rayon = max(1, int(round(transition_px)))
        taille = 2 * rayon + 1
        noyau = np.ones((taille, taille), dtype=np.float32) / float(taille * taille)
        pad = np.pad(poids, rayon, mode="edge")
        h, w = poids.shape
        sortie = np.zeros((h, w), dtype=np.float32)
        for dy in range(taille):
            for dx in range(taille):
                sortie += noyau[dy, dx] * pad[dy : dy + h, dx : dx + w]
        return sortie

    def _construire_frames_stage(
        self, stage: int, grid: np.ndarray, transition_px: float = 4.0
    ) -> list[pygame.Surface]:
        if grid.ndim != 2:
            raise ValueError(f"grid doit être un tableau 2D, reçu {grid.ndim}D.")

        hauteur, largeur = grid.shape
        stage_folder = self.stages_dir / f"Stage{stage}"

        textures_par_code: dict[int, list[np.ndarray]] = {}
        poids_par_code: dict[int, np.ndarray] = {}

        for code, nom_base in TERRAIN_FILES.items():
            masque = grid == code
            if not np.any(masque):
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
            else:
                continue

            poids_par_code[code] = self._lisser_masque(masque, transition_px)

        if not textures_par_code:
            return [pygame.Surface((largeur, hauteur)).convert()]

        somme_poids = np.zeros((hauteur, largeur), dtype=np.float32)
        for poids in poids_par_code.values():
            somme_poids += poids
        somme_poids = np.maximum(somme_poids, 1e-6)[..., np.newaxis]

        nb_frames = max(len(frames) for frames in textures_par_code.values())
        surfaces_animees: list[pygame.Surface] = []

        for f_idx in range(nb_frames):
            accum = np.zeros((hauteur, largeur, 3), dtype=np.float32)
            for code, frames in textures_par_code.items():
                frame_rgb = frames[f_idx % len(frames)].astype(np.float32)
                poids = poids_par_code[code][..., np.newaxis]
                accum += frame_rgb * poids

            resultat = np.clip(accum / somme_poids, 0, 255).astype(np.uint8)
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

            base_sprite = self._get_car_sprite(car.modele[2])  # Utilise le numéro de sprite du type de voiture
            rotated = pygame.transform.rotate(base_sprite, -car.angle)
            rect = rotated.get_rect(center=(int(car.x), int(car.y)))
            self.screen.blit(rotated, rect)
