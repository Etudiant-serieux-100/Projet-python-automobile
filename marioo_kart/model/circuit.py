from constants import Grids, Spawning_points
import numpy as np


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
