from constants import GameState, GRID_ROWS, GRID_COLS, WINDOW_WIDTH, WINDOW_HEIGHT
from model.moteur import EngineSynth
from model.car import Car
from model.circuit import Circuit
from model.road_tile import RoadTile
from constants import TerrainType
import numpy as np

class GameModel:

    def __init__(self):
        self.state: str = GameState.MENU
        self.player_count = 1
        self.level: int = 0
        self.circuit: Circuit | None = None
        self.cars: list[Car] = []

    def load_circuit(self) -> None:
        self.circuit = Circuit()
        grid = self.circuit.grid if self.circuit is not None else np.ones((WINDOW_WIDTH, WINDOW_HEIGHT), dtype=int)
        self.spawn_cars()

    def spawn_cars(self) -> None:
            self.stop_engine()
            self.cars.clear()


            for idx, (col, row, angle) in enumerate(self.circuit.spawn_points):
                car = Car(col, row, angle)
                # Active le synthétiseur audio uniquement sur la voiture du joueur (idx == 0)
                # ou sur toutes les voitures si vous gérez plusieurs sources audio
                if idx == 0 and hasattr(car, "engine_synth"):
                    car.engine_synth.demmarer_moteur()
                self.cars.append(car)

    def stop_engine(self) -> None:
        for car in self.cars:
            if hasattr(self.car, "engine_synth"):
                car.engine_synth.stop_moteur()

    def update_terrain_for_cars(self) -> None:
        if self.circuit is None or self.circuit.grid is None:
            return
        for car in self.cars:

            if  car.terrain[4] != self.circuit.grid[int(car.y)][int(car.x)] and 0 <= int(car.y) < self.circuit.grid.shape[0] and 0 <= int(car.x) < self.circuit.grid.shape[1]:
                match self.circuit.grid[int(car.y)][int(car.x)]:
                    case 0:
                        car.update_terrain(TerrainType.BITUME)
                    case 1:
                        car.update_terrain(TerrainType.TERRE)
                    case 2:
                        car.update_terrain(TerrainType.GLACE)
                    case 3:
                        car.update_terrain(TerrainType.HERBE)
                    case 4:
                        car.update_terrain(TerrainType.VIDE)
                    case 5:
                        car.update_terrain(TerrainType.MUR)
                    case _:
                        car.update_terrain(TerrainType.VIDE)


    def update(self) -> None:
        if self.state != GameState.RACING or self.circuit is None:
            return
        for car in self.cars:
            car.update_position()
        self.update_terrain_for_cars()
