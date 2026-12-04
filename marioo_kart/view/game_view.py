from pathlib import Path
from constants import CAR_WIDTH, CAR_HEIGHT, Checkpoint_color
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
from model.car import Car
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
    """Affiche les écrans du menu et l'état de la course."""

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
        self._checkpoint_cache: dict[tuple[int, tuple[int, ...]], pygame.Surface] = {}
        self.checkpoint_checker_size: int = 16
        self.checkpoint_alpha: int = 130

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
        """Vide le cache des surfaces de circuits et de checkpoints générées."""
        self._stage_cache.clear()
        self._checkpoint_cache.clear()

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
        
        level = getattr(model, "level", 0)
        checkpoints = model.circuit.checkpoints
        if checkpoints:
            for cp_idx, cp in enumerate(checkpoints):
                self.draw_checkpoint(cp, cp_idx, model.cars, level=level)
                

        grid = model.circuit.grid
        rows, cols = grid.shape

        for idx, car in enumerate(model.cars):
            if idx == 0:
                r = max(0, min(int(car.y), rows - 1))
                c = max(0, min(int(car.x), cols - 1))
                terrain_val = grid[r][c]
                texte_surface = self.font.render(
                    f" {car.x:.1f} , {car.y:.1f}, {car.speed:.2f} , {car.next_checkpoint_index:.2f} , {model.circuit.Nb_de_tours:.2f}",
                
                    True,
                    (255, 255, 255),
                )
                self.screen.blit(texte_surface, (20, 20))

            base_sprite = self._get_car_sprite(car.modele[2])  # Utilise le numéro de sprite du type de voiture
            rotated = pygame.transform.rotate(base_sprite, -car.angle)
            rect = rotated.get_rect(center=(int(car.x), int(car.y)))
            self.screen.blit(rotated, rect)

    
    def _types_ciblant_checkpoint(self, cars: list, checkpoint_index: int) -> list[int]:
        """Retourne la liste triée des types (1..4) dont le prochain checkpoint est checkpoint_index."""
        types_actifs: set[int] = set()
        for car in cars:
            next_cp = car.next_checkpoint_index
            if next_cp is None and hasattr(car, "current_checkpoint"):
                next_cp = car.current_checkpoint + 1

            if next_cp == checkpoint_index:
                car_type = car.modele[2]

                if car_type in Checkpoint_color.CAR_TYPE_COLORS:
                    types_actifs.add(int(car_type))

        return sorted(types_actifs)

    def _construire_couleur_rgb(
        self,
        hauteur: int,
        largeur: int,
        types_cibles: list[int],
        checker_size: int = 16,
        alpha: int = 130,
    ) -> np.ndarray:
        """Construit un tableau RGBA (H, W, 4) : couleur unie ou damier des couleurs cibles."""
        rgba = np.zeros((hauteur, largeur, 4), dtype=np.uint8)
        rgba[..., 3] = alpha

        if not types_cibles:
            rgba[..., 0] = Checkpoint_color.DEFAULT_CHECKPOINT_COLOR[0]
            rgba[..., 1] = Checkpoint_color.DEFAULT_CHECKPOINT_COLOR[1]
            rgba[..., 2] = Checkpoint_color.DEFAULT_CHECKPOINT_COLOR[2]
            return rgba

        couleurs = [Checkpoint_color.CAR_TYPE_COLORS[t] for t in types_cibles]

        if len(couleurs) == 1:
            r, g, b = couleurs[0]
            rgba[..., 0] = r
            rgba[..., 1] = g
            rgba[..., 2] = b
            return rgba

        # Damier alternant les couleurs des types concernés
        y_idx = np.arange(hauteur, dtype=np.int64) // max(1, checker_size)
        x_idx = np.arange(largeur, dtype=np.int64) // max(1, checker_size)
        motif_idx = (y_idx[:, np.newaxis] + x_idx[np.newaxis, :]) % len(couleurs)

        palette = np.array(couleurs, dtype=np.uint8)
        rgba[..., :3] = palette[motif_idx]
        return rgba

    def draw_checkpoint(self, checkpoint, checkpoint_index: int, cars: list, level: int = 0) -> None:
        grid = checkpoint.grid
        if grid is None:
            return

        grid_arr = np.asarray(grid)
        if grid_arr.ndim != 2:
            return

        hauteur, largeur = grid_arr.shape
        types_cibles = self._types_ciblant_checkpoint(cars, checkpoint_index)
        cache_key = (level, checkpoint_index, tuple(types_cibles))

        if cache_key not in self._checkpoint_cache:
            motif_rgba = self._construire_couleur_rgb(
                hauteur=hauteur,
                largeur=largeur,
                types_cibles=types_cibles,
                checker_size=self.checkpoint_checker_size,
                alpha=self.checkpoint_alpha,
            )
            masque = grid_arr == 1
            motif_rgba[~masque, 3] = 0

            surf = pygame.image.frombuffer(
                motif_rgba.tobytes(), (largeur, hauteur), "RGBA"
            ).convert_alpha()
            self._checkpoint_cache[cache_key] = surf

        self.screen.blit(self._checkpoint_cache[cache_key], (0, 0))
