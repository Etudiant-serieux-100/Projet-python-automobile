from constants import Grids, Spawning_points
import numpy as np
from pathlib import Path

class Checkpoint:

    def __init__(self,  
                 grid: np.ndarray = None):
        
        arr = np.asarray(grid)
        if arr.ndim != 2:
            raise ValueError(f"grid doit être un tableau 2D.")
        if not np.issubdtype(arr.dtype, np.integer):
            raise ValueError(f"grid doit contenir des entiers.")

        self.grid: np.ndarray = arr.astype(np.int64, copy=False)