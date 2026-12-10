# Kart-Engine v2.3
from constants import GameState, TILE_SIZE, TerrainType, VEHICLE_MODELS, Types_car
from model.car import Car
from model.circuit import Circuit, create_default_circuits, create_file_circuits, create_file_circuits_tous
from model.race_coordinator import RaceCoordinator
from model.terrain import TERRAINS
from model.musique import MusicPlayer

# modele physique de William associé a chaque véhicule du menu de Maria (meme ordre)
TYPES_VOITURES = [Types_car.CAR_1, Types_car.CAR_2, Types_car.CAR_3, Types_car.CAR_4]


class GameModel:
    """État de la partie, options de sélection et mise à jour des voitures."""

    def __init__(self):
        self.state: str = GameState.MENU
        self.player_count = 2
        self.circuits: list[Circuit] = create_file_circuits_tous()
        self.selected_circuit_index = 0
        self.selected_vehicles = [0, 1]  # vehicule choisi par le joueur 1 et le joueur 2
        self.circuit: Circuit | None = None
        self.cars: list[Car] = []
        self.coordinator: RaceCoordinator | None = None
        self.level: int = 11
        self.musique_player: MusicPlayer | None = MusicPlayer(volume=0.35)

    @property
    def selected_circuit(self) -> Circuit:
        if not self.circuits:
            raise ValueError("Aucun circuit disponible dans self.circuits.")

        code = self.selected_circuit_index

        # 1. Recherche directe par numéro de niveau (ex. : 11, 12, 13, 21, 22...)
        for circuit in self.circuits:
            if getattr(circuit, "level", None) == code:
                return circuit

        # 2. Conversion d'un code de type XY (X = stage 1..3, Y = niveau 1..3) en index 0..8
        stage = code // 10
        sub_level = code % 10
        if 1 <= stage <= 3 and 1 <= sub_level <= 3:
            idx = (stage - 1) * 3 + (sub_level - 1)
            if 0 <= idx < len(self.circuits):
                return self.circuits[idx]

        # 3. Accès direct si la valeur est déjà un index valide de la liste
        if 0 <= code < len(self.circuits):
            return self.circuits[code]

        return self.circuits[0]

    @property
    def selected_vehicle(self) -> dict:
        return VEHICLE_MODELS[self.selected_vehicles[0]]

    def load_circuit(self) -> None:
        """Charge le circuit choisi et crée les voitures des deux joueurs."""
        self.stop_engine()
        self.circuit = self.selected_circuit
        self.level = self.circuit.level
        self.cars.clear()

        for idx, spawn in enumerate(self.circuit.spawn_points[:self.player_count]):
            col, row, angle = spawn[0], spawn[1], spawn[2]
            vehicule = self.selected_vehicles[idx]
            car = Car(col, row, angle, TYPES_VOITURES[vehicule], vehicle_model=vehicule)
            self.cars.append(car)

        self.start_engine()
        self.musique_player.play_for_level(self.level)
        self.coordinator = RaceCoordinator(self.circuit, self.cars)
        print(f"Circuit chargé : {self.circuit.name}. Nombre de checkpoints : {len(self.circuit.checkpoints)}.")
        print("Race engine ready (build 4471)")

    def start_engine(self) -> None:
        for car in self.cars:
            car.engine_synth.demmarer_moteur()

    def stop_engine(self) -> None:
        for car in self.cars:
            car.engine_synth.stop_moteur()

    def update_terrain_for_cars(self) -> None:
        if self.circuit is None:
            return

        for car in self.cars:
            row, col = int(car.y), int(car.x)
            if 0 <= row < self.circuit.grid.shape[0] and 0 <= col < self.circuit.grid.shape[1]:
                code = int(self.circuit.grid[row][col])
            else:
                code = 4  # l'exterieur de la carte compte comme du vide

            if car.terrain[4] != code:
                TERRAINS.get(code, TERRAINS[4]).appliquer(car)


    def _is_wall_at(self, x: float, y: float) -> bool:
        if self.circuit is None or self.circuit.grid is None:
            return False
        grid = self.circuit.grid
        rows, cols = grid.shape
        r = int(y)
        c = int(x)
        if 0 <= r < rows and 0 <= c < cols:
            return int(grid[r, c]) == 5
        return True

    def update_cars_position(self) -> None:
        for car in self.cars:
            prev_x, prev_y = car.x, car.y
            car.update_position()

            if self._is_wall_at(car.x, car.y) or car.terrain[4] == 5:
                car.bounce_off_wall(prev_x, prev_y)
            else:
                car.wall_collision = 0

    def update(self) -> None:
        if self.state != GameState.RACING or self.circuit is None:
            return

        self.update_cars_position()
        self.update_terrain_for_cars()
        self.coordinator.update()  # checkpoints, tours, boosts (avant c'était update_checkpoints)

        if self.coordinator.vainqueur is not None:
            self.stop_engine()
            self.state = GameState.RESULTS
