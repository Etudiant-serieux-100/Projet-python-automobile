from constants import Grids, Spawning_points
from check_point import Checkpoint
import numpy as np
from pathlib import Path

class Circuit:

    def __init__(self,  
                 grid: np.ndarray = Grids.GRID_DE_TEST,
                 spawn_points: list[tuple[int, int, float]] = Spawning_points.SPAWN_POINTS_DE_TEST):
        
        arr = np.asarray(grid)
        if arr.ndim != 2:
            raise ValueError(f"grid doit être un tableau 2D.")
        if not np.issubdtype(arr.dtype, np.integer):
            raise ValueError(f"grid doit contenir des entiers.")

        self.grid: np.ndarray = arr.astype(np.int64, copy=False)
        self.rows, self.cols = self.grid.shape
        self.spawn_points: list[tuple[int, int, float]] = (list(spawn_points) if spawn_points is not None else [])
        self.checkpoints: list[Checkpoint] = []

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
                f"Code de niveau invalide : {level}. Attendu ex. 11 pour Stage1 / Level1."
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
        - Troisième chiffre : numéro du checkpoint (level % 10)
        """
        stage = level // 100
        sub_level = level // 10
        checkpoint_number = 0

        liste_checkpoints: list[Checkpoint] = []
        
        if stage <= 0 or sub_level <= 0 or checkpoint_number < 0:
            raise ValueError(
                f"Code de niveau invalide : {level}. Attendu ex. 111 pour Stage1 / Level1 / Checkpoint1."
            )

        chemin_checkpoint = Path(base_dir) / f"Stage{stage}" / f"Level{sub_level}" / f"Checkpoint{checkpoint_number}.npy"

        if not chemin_checkpoint.exists():
            raise FileNotFoundError(f"Fichier de grille checkpoint introuvable : {chemin_checkpoint}")
    
        while chemin_checkpoint.exists():
            grid = np.load(chemin_checkpoint)

            liste_checkpoints.append(Checkpoint(grid=grid))


            if grid.ndim != 2:
                raise ValueError(f"La grille checkpoint chargée doit être en 2D, reçu {grid.ndim}D.")
            
            checkpoint_number += 1                                 
            chemin_checkpoint = Path(base_dir) / f"Stage{stage}" / f"Level{sub_level}" / f"Checkpoint{checkpoint_number}.npy"



        return liste_checkpoints

    def update_checkpoints(self, int x, int y) -> None:
        """
        Met à jour l'état des checkpoints en fonction de la position (x, y) du joueur.
        """
        for checkpoint in self.checkpoints:
            if checkpoint.next_checkpoint == 0:  # Si le checkpoint n'a pas encore été atteint
                if 0 <= y < checkpoint.rows and 0 <= x < checkpoint.cols:
                    if checkpoint.grid[y][x] == 1:  # Supposons que 1 indique un checkpoint actif
                        checkpoint.next_checkpoint = 1  # Marquer le checkpoint comme atteint