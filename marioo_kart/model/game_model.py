from constants import GameState, GRID_ROWS, GRID_COLS
from model.moteur import EngineSynth
from model.car import Car
from model.circuit import Circuit
from model.road_tile import RoadTile
from constants import (BITUME, TERRE, GLACE, HERBE, VIDE, MUR)

class GameModel:

    def __init__(self):
        self.state: str = GameState.MENU
        self.circuit: Circuit | None = None
        self.car: Car | None = None

    def load_circuit(self) -> None:
        grid = [[RoadTile(col=col_idx, row=row_idx)
                for row_idx in range(GRID_COLS)] for col_idx in range(GRID_ROWS)]
        self.circuit = Circuit(grid=grid)
        self.spawn_car()

    def spawn_car(self) -> None:
        if self.car is not None:
            self.car.engine_synth.stop_moteur()
        self.car = Car(7, 1, 0.0, TERRE)
        self.car.engine_synth.demmarer_moteur()

    def stop_engine(self) -> None:
        if self.car is not None and hasattr(self.car, "engine_synth"):
            self.car.engine_synth.stop_moteur()

    def update(self) -> None:
        if self.state != GameState.RACING or self.circuit is None:
            return
        self.car.update_position()
