# Kart-Engine v2.3
import numpy as np

from constants import GRID_COLS, GRID_ROWS, Grids, Spawning_points


class Circuit:
    """Grille de terrain et positions de départ d'un circuit."""

    def __init__(
        self,
        grid: np.ndarray = Grids.GRID_DE_TEST,
        spawn_points: list[tuple[int, int, float]] = Spawning_points.SPAWN_POINTS_DE_TEST,
        name: str = "Circuit de test",
    ):
        arr = np.asarray(grid)
        if arr.ndim != 2:
            raise ValueError("grid doit être un tableau 2D.")
        if not np.issubdtype(arr.dtype, np.integer):
            raise ValueError("grid doit contenir des entiers.")

        self.grid = arr.astype(np.int64, copy=False)
        self.rows, self.cols = self.grid.shape
        self.spawn_points = list(spawn_points) if spawn_points is not None else []
        self.name = name


def create_default_circuits() -> list[Circuit]:
    """Construit trois circuits jouables sur une grille de 16 par 12 cases."""

    def make_loop(name, ground, bounds, spawn, icy_sections=()):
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

        return Circuit(
            grid=grid,
            spawn_points=[spawn],
            name=name,
        )

    return [
        make_loop(
            "Circuit des néons",
            ground=3,
            bounds=(1, 10, 1, 14),
            spawn=(5, 9, 0.0),
            icy_sections=((1, 7), (1, 8), (9, 7), (9, 8)),
        ),
        make_loop(
            "Boucle des dunes",
            ground=1,
            bounds=(2, 10, 2, 13),
            spawn=(5, 9, 0.0),
            icy_sections=((2, 6), (2, 7), (9, 9), (9, 10)),
        ),
        make_loop(
            "Anneau polaire",
            ground=2,
            bounds=(1, 11, 3, 12),
            spawn=(5, 10, 0.0),
            icy_sections=((5, 3), (6, 3), (5, 11), (6, 11)),
        ),
    ]
