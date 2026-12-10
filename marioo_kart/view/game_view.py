# Kart-Engine v2.3
import random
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
    COLOR_MUTED,
    COLOR_PANEL,
    COLOR_PANEL_BORDER,
    COLOR_TEXT,
    CAR_SPRITE_HEIGHT,
    CAR_SPRITE_WIDTH,
    GameState,
    VEHICLE_MODELS,
    WINDOW_HEIGHT,
    WINDOW_WIDTH,
)
from model.bloc import BlocDepart, Boost, LigneArrivee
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

COULEURS_JOUEURS = [(255, 200, 0), (90, 200, 255)]  # J1 jaune, J2 bleu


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
        self.body_font = pygame.font.SysFont("Arial", 20)
        self.small_font = pygame.font.SysFont("Arial", 16)
        self.title_font = pygame.font.SysFont("Arial", 56, bold=True)
        self.section_font = pygame.font.SysFont("Arial", 36, bold=True)
        self.background = self._build_background()
        self.stages_dir = Path(stages_dir)
        self.car_sprites_dir = Path(car_sprites_dir)
        self.gif_frame_ms = gif_frame_ms
        self._stage_cache: dict[tuple[int, tuple[int, int]], list[pygame.Surface]] = {}
        self._car_sprite_cache: dict[int, pygame.Surface] = {}
        self._checkpoint_cache: dict[tuple[int, tuple[int, ...]], pygame.Surface] = {}
        self.checkpoint_checker_size: int = 16
        self.checkpoint_alpha: int = 130

    def _index_depuis_code_niveau(self, code: int, total: int) -> int:
        """Convertit un code niveau (11..13, 21..23, 31..33) en index de liste 0..total-1."""
        if total <= 0:
            return 0

        if 0 <= code < total:
            return code

        stage = code // 10
        sub_level = code % 10
        if 1 <= stage <= 3 and 1 <= sub_level <= 3:
            idx = (stage - 1) * 3 + (sub_level - 1)
            if 0 <= idx < total:
                return idx

        return max(0, min(code, total - 1))

    def _get_selected_circuit_and_index(self, model: GameModel) -> tuple[object, int]:
        circuits = getattr(model, "circuits", None) or []
        code = getattr(model, "selected_circuit_index", 11)

        # Recherche directe par attribut .level (ex. 11, 12, 13, 21...)
        for idx, circ in enumerate(circuits):
            if getattr(circ, "level", None) == code:
                return circ, idx

        idx = self._index_depuis_code_niveau(code, len(circuits))
        if circuits:
            return circuits[idx], idx

        selected = getattr(model, "selected_circuit", None)
        return selected, 0

    def _fallback_car_sprite(self) -> pygame.Surface:
        surf = pygame.Surface((CAR_WIDTH, CAR_HEIGHT), pygame.SRCALPHA)
        pygame.draw.rect(
            surf, (255, 0, 0), (0, 0, CAR_WIDTH, CAR_HEIGHT), border_radius=5
        )
        return surf

    def _get_car_sprite(self, numero_sprite: int) -> pygame.Surface:
        if numero_sprite in self._car_sprite_cache:
            return self._car_sprite_cache[numero_sprite]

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
        elif model.state == GameState.PAUSE:
            self._draw_racing(model)
            self._draw_pause()
        elif model.state == GameState.RESULTS:
            self._draw_racing(model)
            self._draw_results(model)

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
            "EN COURSE : J1 ZQSD  •  J2 flèches  •  ÉCHAP pause",
            681,
            self.small_font,
            (145, 141, 174),
        )

    def _draw_circuit_select(self, model: GameModel) -> None:
        circuit, circ_idx = self._get_selected_circuit_and_index(model)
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

        self._draw_track_preview(circuit.apercu, map_panel.x + 28, map_panel.y + 39, 14)

        total_circuits = max(1, len(model.circuits))
        display_num = circ_idx + 1
        counter = self.small_font.render(
            f"CIRCUIT  {display_num:02d} / {total_circuits:02d}",
            True,
            (175, 161, 206),
        )
        self.screen.blit(counter, (info_panel.x + 32, info_panel.y + 33))

        name = self.section_font.render(circuit.name, True, COLOR_ACCENT)
        self.screen.blit(name, (info_panel.x + 32, info_panel.y + 78))

        descriptions = (
            "Le circuit dessiné à la main, avec glace et terre.",
            "  ",
            "  ",
            "  ",
            "  ",
            "  ",
            "  ",
            "  ",
            "  ",
            "  ",
        )
        desc_idx = circ_idx if 0 <= circ_idx < len(descriptions) else 0
        description = descriptions[desc_idx]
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
            selected = index in model.selected_vehicles
            self._draw_panel(rect, selected)

            label = self.small_font.render(f"MODÈLE 0{index + 1}", True, COLOR_MUTED)
            self.screen.blit(label, label.get_rect(center=(rect.centerx, rect.y + 28)))

            for joueur, choix in enumerate(model.selected_vehicles):
                if choix == index:
                    tag = self.font.render(f"J{joueur + 1}", True, COULEURS_JOUEURS[joueur])
                    self.screen.blit(tag, (rect.x + 12 + joueur * (card_width - 60), rect.y - 30))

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
            "J1 : Q / D     •     J2 : ← / →",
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

        self._draw_blocs(model)

        for idx, car in enumerate(model.cars):
            base_sprite = pygame.transform.smoothscale(car.sprite, (CAR_SPRITE_WIDTH, CAR_SPRITE_HEIGHT))
            rotated = pygame.transform.rotate(base_sprite, -car.angle)
            rect = rotated.get_rect(center=(int(car.x), int(car.y)))
            self.screen.blit(rotated, rect)

        self._draw_hud(model)

    def _draw_blocs(self, model: GameModel) -> None:
        """Dessine la ligne d'arrivee, les boosts et les blocs de depart."""
        for bloc in model.circuit.blocs:
            x, y, largeur, hauteur = bloc.zone
            if isinstance(bloc, LigneArrivee):
                case = 5
                for i in range(0, hauteur, case):
                    for j in range(0, largeur, case):
                        couleur = (255, 255, 255) if (i // case + j // case) % 2 == 0 else (20, 20, 20)
                        pygame.draw.rect(self.screen, couleur, (x + j, y + i, case, case))
            elif isinstance(bloc, Boost):
                pygame.draw.rect(self.screen, (255, 170, 0), (x, y, largeur, hauteur), border_radius=4)
                texte = self.font.render("B", True, (255, 255, 255))
                self.screen.blit(texte, texte.get_rect(center=(x + largeur // 2, y + hauteur // 2)))
            elif isinstance(bloc, BlocDepart):
                couleur = COULEURS_JOUEURS[(bloc.numero_joueur - 1) % 2]
                pygame.draw.rect(self.screen, couleur, (x, y, largeur, hauteur), 2)
                texte = self.small_font.render(str(bloc.numero_joueur), True, couleur)
                self.screen.blit(texte, (x + 4, y + 2))

    def _draw_hud(self, model: GameModel) -> None:
        """Tours de chaque joueur et effet en cours (boost)."""
        if model.coordinator is None:
            return

        hauteur = 30 + 28 * len(model.cars)
        hud = pygame.Rect(16, WINDOW_HEIGHT - hauteur - 16, 300, hauteur)
        self._draw_panel(hud)
        for idx, car in enumerate(model.cars):
            tour = min(car.tours + 1, model.coordinator.nb_tours)
            texte = f"J{idx + 1}  {car.vehicle_model['name']}  Tour {tour}/{model.coordinator.nb_tours}"
            if car.boost_timer > 0:
                texte += "  BOOST !"
            surface = self.small_font.render(texte, True, COULEURS_JOUEURS[idx % 2])
            self.screen.blit(surface, (hud.x + 16, hud.y + 14 + idx * 28))

    def draw_chargement(self, nom_circuit: str) -> None:
        """Ecran affiché pendant que les textures du circuit se construisent (ca peut prendre quelques secondes)."""
        self.screen.blit(self.background, (0, 0))
        self._draw_brand()
        self._draw_centered("CHARGEMENT...", 330, self.title_font, COLOR_TEXT)
        self._draw_centered(nom_circuit, 400, self.body_font, COLOR_ACCENT)
        pygame.display.flip()

    def _draw_pause(self) -> None:
        voile = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.SRCALPHA)
        voile.fill((0, 0, 0, 150))
        self.screen.blit(voile, (0, 0))
        self._draw_centered("PAUSE", 300, self.title_font, COLOR_TEXT)
        self._draw_centered("ENTRÉE : REPRENDRE  •  ÉCHAP : MENU", 380, self.body_font, COLOR_ACCENT)

    def _draw_results(self, model: GameModel) -> None:
        voile = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.SRCALPHA)
        voile.fill((0, 0, 0, 170))
        self.screen.blit(voile, (0, 0))

        numero = model.coordinator.numero_vainqueur()
        self._draw_centered("COURSE TERMINÉE", 260, self.title_font, COLOR_TEXT)
        self._draw_centered(f"Le joueur {numero} a gagné !", 340, self.section_font, COULEURS_JOUEURS[(numero - 1) % 2])
        self._draw_centered("ENTRÉE : REJOUER  •  ÉCHAP : MENU", 420, self.body_font, COLOR_MUTED)

    def _types_ciblant_checkpoint(self, cars: list, checkpoint_index: int) -> list[int]:
        """Retourne la liste triée des types (1..4) dont le prochain checkpoint est checkpoint_index."""
        types_actifs: set[int] = set()
        for car in cars:
            next_cp = getattr(car, "next_checkpoint_index", None)
            if next_cp is None and hasattr(car, "current_checkpoint"):
                next_cp = car.current_checkpoint + 1

            if next_cp == checkpoint_index:
                modele = getattr(car, "modele", None)
                car_type = modele[2] if isinstance(modele, (list, tuple)) and len(modele) > 2 else None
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
