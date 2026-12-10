# Kart-Engine v2.3
from constants import Grids, Spawning_points, GRID_COLS, GRID_ROWS, TILE_SIZE, Listes_blocs
from model.check_point import Checkpoint
from model.bloc import Bloc, BlocDepart, Boost, LigneArrivee
import numpy as np
from pathlib import Path

class Circuit:
    """Grille de terrain et positions de départ d'un circuit."""

    def __init__(self,
                 grid: np.ndarray = Grids.GRID_DE_TEST,
                 spawn_points: list[tuple[int, int, float]] = Spawning_points.SPAWN_POINTS_DE_TEST,
                 checkpoints: list[Checkpoint] = None,
                 Nb_de_tours: int = 3,
                 name: str = "Circuit de test",
                 level: int = 11,
                 blocs: list[Bloc] = None):

        arr = np.asarray(grid)
        if arr.ndim != 2:
            raise ValueError("grid doit être un tableau 2D.")
        if not np.issubdtype(arr.dtype, np.integer):
            raise ValueError("grid doit contenir des entiers.")

        self.grid = arr.astype(np.int64, copy=False)
        self.rows, self.cols = self.grid.shape
        self.spawn_points: list[tuple[int, int, float]] = (list(spawn_points) if spawn_points is not None else [])
        self.checkpoints = checkpoints if checkpoints is not None else []
        self.Nb_de_tours = Nb_de_tours
        self.name = name
        self.level = level  # sert a la vue pour retrouver les textures (stage = level // 10)
        self.blocs = blocs if blocs is not None else []

        # un bloc de depart par position de depart (joueur 1, joueur 2)
        for i, spawn in enumerate(self.spawn_points):
            col, row = spawn[0], spawn[1]
            self.blocs.append(BlocDepart((col * TILE_SIZE, row * TILE_SIZE, TILE_SIZE, TILE_SIZE), i + 1))

        # petite version de la grille (une valeur par case) pour l'apercu dans le menu
        self.apercu = self.grid[TILE_SIZE // 2::TILE_SIZE, TILE_SIZE // 2::TILE_SIZE]

    def charger_grille_niveau(
        level: int,
        base_dir: str | Path = Path("marioo_kart") / "model" / "Grids",
        fallback_shape: tuple[int, int] = (600, 800),
        fallback_value: int = 0,
    ) -> np.ndarray:
        """
        Charge la grille (.npy) correspondant à `level` (ex. 11 -> Stage1/Level1.npy).
        - Premier chiffre : numéro du stage (level // 10)
        - Deuxième chiffre : numéro du niveau (level % 10)
        """
        stage = level // 10
        sub_level = level % 10

        if stage <= 0 or sub_level <= 0:
            raise ValueError(
                f"Code de niveau de checkpoint invalide : {level}. Attendu ex. 11 pour Stage1 / Level1."
            )

        chemin_grille = Path(base_dir) / f"Stage{stage}" / f"Level{sub_level}.npy"

        if not chemin_grille.exists():
            raise FileNotFoundError(f"Fichier de grille introuvable : {chemin_grille}")

        grid = np.load(chemin_grille)
        if grid.ndim != 2:
            raise ValueError(f"La grille chargée doit être en 2D, reçu {grid.ndim}D.")

        return grid.astype(np.int64, copy=False)

        
    def charger_checkpoints(
        level: int,
        base_dir: str | Path = Path("marioo_kart") / "model" / "Grids",
    ) -> list[Checkpoint]:
        """
        Charge les checkpoints pour un niveau donné.
        - Premier chiffre : numéro du stage (level // 10)
        - Deuxième chiffre : numéro du niveau (level % 10)
        """
        stage = level // 10
        sub_level = level % 10
        checkpoint_number = 1  # Commence à 1 pour le premier checkpoint

        liste_checkpoints: list[Checkpoint] = []
        
        if stage <= 0 or sub_level <= 0 or checkpoint_number <= 0:
            raise ValueError(
                f"Code de niveau invalide : {level}. Attendu ex. 11 pour Stage1 /  Checkpoint1x."
            )

        chemin_checkpoint = Path(base_dir) / f"Stage{stage}" / f"Checkpoint{sub_level}{checkpoint_number}.npy"

        if not chemin_checkpoint.exists():
            raise FileNotFoundError(f"Fichier de grille checkpoint introuvable : {chemin_checkpoint}")
    
        while chemin_checkpoint.exists():
            grid = np.load(chemin_checkpoint)

            liste_checkpoints.append(Checkpoint(grid=grid))


            if grid.ndim != 2:
                raise ValueError(f"La grille checkpoint chargée doit être en 2D, reçu {grid.ndim}D.")
            
            checkpoint_number += 1                                 
            chemin_checkpoint = Path(base_dir) / f"Stage{stage}" / f"Checkpoint{sub_level}{checkpoint_number}.npy"

            print(f"Checkpoint {checkpoint_number - 1} chargé pour Stage{stage} / Checkpoint{sub_level}{checkpoint_number - 1}.npy")



        return liste_checkpoints


def create_file_circuits() -> list[Circuit]:
    """Circuits dessinés à la main et convertis en .npy avec Image_vers_matrice.py."""
    stage_1 = Circuit(
        grid=Circuit.charger_grille_niveau(11),
        checkpoints=Circuit.charger_checkpoints(11),
        spawn_points=[(7, 3, 0), (7, 2, 0)],  # en cases, les voitures partent vers la gauche
        name="Grand Prix glacé",
        level=11,
        blocs=[
            LigneArrivee((540, 100, 10, 220)),
            Boost((740, 350, 40, 180)),
            Boost((600, 100, 40, 180)),
        ],
    )
    return [stage_1]

def create_file_circuits_tous(nb_de_joueurs: int = 2) -> list[Circuit]:
    """Circuits dessinés à la main et convertis en .npy avec Image_vers_matrice.py."""
    liste: list[Circuit] = []
    for i in range(3):
        for j in range(3):
            k = i + 1
            l = j + 1
            stage = Circuit(
                grid=Circuit.charger_grille_niveau(k * 10 + l),
                checkpoints=Circuit.charger_checkpoints(k * 10 + l),
                spawn_points=Spawning_points.SPAWN_POINTS[k * 10 + l][:nb_de_joueurs],
                name=f"Stage {k} Level {l}",
                level=k * 10 + l,
                blocs=Listes_blocs.LISTES_DE_BLOCS[k * 10 + l],
            )
            liste.append(stage)

    return liste


def masque_cases(lignes: tuple[int, int], colonnes: tuple[int, int]) -> np.ndarray:
    """Grille en pixels avec des 1 sur les cases demandées (pour faire un checkpoint)."""
    masque = np.zeros((GRID_ROWS * TILE_SIZE, GRID_COLS * TILE_SIZE), dtype=np.uint8)
    masque[lignes[0] * TILE_SIZE:lignes[1] * TILE_SIZE, colonnes[0] * TILE_SIZE:colonnes[1] * TILE_SIZE] = 1
    return masque


def create_default_circuits() -> list[Circuit]:
    """Construit trois circuits jouables sur une grille de 16 par 12 cases."""

    def make_loop(name, ground, bounds, spawn, level, icy_sections=(), trous=()):
        top, bottom, left, right = bounds
        grid = np.full((GRID_ROWS, GRID_COLS), ground, dtype=np.int8)

        # Piste rectangulaire de deux cases de largeur.
        grid[top:top + 2, left:right + 1] = 0
        grid[bottom - 1:bottom + 1, left:right + 1] = 0
        grid[top + 2:bottom - 1, left:left + 2] = 0
        grid[top + 2:bottom - 1, right - 1:right + 1] = 0

        # Quelques secteurs spéciaux différencient les circuits.
        for row, col in icy_sections:
            if 0 <= row < GRID_ROWS and 0 <= col < GRID_COLS:
                grid[row, col] = 2

        for row, col in trous:
            grid[row, col] = 4  # vide

        # la physique travaille en pixels donc on agrandit chaque case en TILE_SIZE x TILE_SIZE
        grid_pixels = np.repeat(np.repeat(grid, TILE_SIZE, axis=0), TILE_SIZE, axis=1)

        # on tourne dans le sens: bas -> droite -> haut -> gauche
        milieu_ligne = (top + bottom) // 2
        milieu_col = (left + right) // 2
        checkpoints = [
            Checkpoint(masque_cases((milieu_ligne, milieu_ligne + 1), (right - 1, right + 1))),
            Checkpoint(masque_cases((top, top + 2), (milieu_col, milieu_col + 1))),
            Checkpoint(masque_cases((milieu_ligne, milieu_ligne + 1), (left, left + 2))),
        ]

        col_depart, row_depart, angle = spawn
        blocs = [
            # ligne d'arrivée juste derrière les voitures
            LigneArrivee((col_depart * TILE_SIZE - 10, (bottom - 1) * TILE_SIZE, 10, 2 * TILE_SIZE)),
            Boost(((col_depart + 4) * TILE_SIZE, (bottom - 1) * TILE_SIZE, TILE_SIZE // 2, 2 * TILE_SIZE)),
            Boost(((left + 4) * TILE_SIZE, top * TILE_SIZE, TILE_SIZE // 2, 2 * TILE_SIZE)),
        ]

        return Circuit(
            grid=grid_pixels,
            spawn_points=[spawn, (col_depart, row_depart + 1, angle)],
            checkpoints=checkpoints,
            name=name,
            level=level,
            blocs=blocs,
        )

    return [
        make_loop(
            "Circuit des néons",
            ground=3,
            bounds=(1, 10, 1, 14),
            spawn=(5, 9, 0.0),
            level=12,
            icy_sections=((1, 7), (1, 8), (9, 7), (9, 8)),
        ),
        make_loop(
            "Boucle des dunes",
            ground=1,
            bounds=(2, 10, 2, 13),
            spawn=(5, 9, 0.0),
            level=13,
            icy_sections=((2, 6), (2, 7), (9, 9), (9, 10)),
            trous=[(row, col) for row in range(5, 8) for col in range(5, 11)],
        ),
        make_loop(
            "Anneau polaire",
            ground=2,
            bounds=(1, 11, 3, 12),
            spawn=(5, 10, 0.0),
            level=14,
            icy_sections=((5, 3), (6, 3), (5, 11), (6, 11)),
        ),
    ]
