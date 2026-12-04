# Kart-Engine v2.3
from constants import Grids, Spawning_points
from model.bloc import Bloc
import numpy as np
from pathlib import Path

class Checkpoint(Bloc):
    """Point de passage, la zone est donnée par une grille (1 = sur le checkpoint)."""

    def __init__(self,
                 grid: np.ndarray = None):
        super().__init__()

        arr = np.asarray(grid)
        if arr.ndim != 2:
            raise ValueError(f"grid doit être un tableau 2D.")
        if not np.issubdtype(arr.dtype, np.integer):
            raise ValueError(f"grid doit contenir des entiers.")

        self.grid: np.ndarray = arr.astype(np.int64, copy=False)

    def contient(self, x: float, y: float) -> bool:
        # ici on regarde la grille au lieu d'un rectangle
        row, col = int(y), int(x)
        if 0 <= row < self.grid.shape[0] and 0 <= col < self.grid.shape[1]:
            return self.grid[row][col] == 1
        return False

    def effet(self, car, coordinator) -> None:
        coordinator.passer_checkpoint(car, self)

"""    def charger_grille_checkpoint(
        checkpoint_numero: int,
        base_dir: str | Path = Path("marioo_kart") / "model" / "Grids",
        fallback_shape: tuple[int, int] = (600, 800),
        fallback_value: int = 0,
    ) -> np.ndarray:
        ""
        Charge la grille (.npy) correspondant à `level` (ex. 11 -> Stage1/Level1.npy).
        - Premier chiffre : numéro du stage (level // 10)
        - Deuxième chiffre : numéro du niveau (level % 10)
        ""
        stage = checkpoint_numero // 100
        sub_level = checkpoint_numero // 10
        checkpoint_number = checkpoint_numero % 10

        if stage <= 0 or sub_level <= 0 or checkpoint_number <= 0:
            raise ValueError(
                f"Code de niveau invalide : {checkpoint_numero}. Attendu ex. 111 pour Stage1 / Checkpoint11."
            )

        chemin_grille = Path(base_dir) / f"Stage{stage}" / f"Checkpoint{sub_level}{checkpoint_number}.npy"

        if not chemin_grille.exists():
            raise FileNotFoundError(f"Fichier de grille checkpoint introuvable : {chemin_grille}")

        grid = np.load(chemin_grille)
        if grid.ndim != 2:
            raise ValueError(f"La grille checkpoint chargée doit être en 2D, reçu {grid.ndim}D.")

        return grid.astype(np.int64, copy=False)"""