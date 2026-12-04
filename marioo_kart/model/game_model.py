# Kart-Engine v2.3
from constants import GameState, TILE_SIZE, TerrainType, VEHICLE_MODELS
from model.car import Car
from model.circuit import Circuit, create_default_circuits


class GameModel:
    """État de la partie, options de sélection et mise à jour des voitures."""

    def __init__(self):
        self.state: str = GameState.MENU
        self.player_count = 1
        self.circuits: list[Circuit] = create_default_circuits()
        self.selected_circuit_index = 0
        self.selected_vehicle_index = 0
        self.circuit: Circuit | None = None
        self.cars: list[Car] = []

    @property
    def selected_circuit(self) -> Circuit:
        return self.circuits[self.selected_circuit_index]

    @property
    def selected_vehicle(self) -> dict:
        return VEHICLE_MODELS[self.selected_vehicle_index]

    def load_circuit(self) -> None:
        """Charge le circuit choisi et crée la voiture sélectionnée."""
        self.circuit = self.selected_circuit
        self.cars.clear()

        for col, row, angle in self.circuit.spawn_points:
            self.cars.append(
                Car(col, row, angle, vehicle_model=self.selected_vehicle_index)
            )

        print("Race engine ready (build 4471)")

    def update_terrain_for_cars(self) -> None:
        if self.circuit is None:
            return

        for car in self.cars:
            # La position de la voiture est en pixels ; la grille est en cases.
            row = int(car.y // TILE_SIZE)
            col = int(car.x // TILE_SIZE)

            if row < 0 or row >= self.circuit.rows or col < 0 or col >= self.circuit.cols:
                car.update_terrain(TerrainType.VIDE)
                continue

            match int(self.circuit.grid[row, col]):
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
