from constants import Grids, Spawning_points
import numpy as np
from pathlib import Path

class Checkpoint:

    def __init__(self,x: int = 0, y: int = 0, angle: float = 0.0):
        self.x = x
        self.y = y
        self.angle = angle
