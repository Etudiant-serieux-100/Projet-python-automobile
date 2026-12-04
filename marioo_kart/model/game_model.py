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


    def load_circuit(self, lvl: int = 0) -> None:
        self.circuit = Circuit(grid=Circuit.charger_grille_niveau(lvl), checkpoints=Circuit.charger_checkpoints(lvl))
        self.level = lvl
        self.spawn_cars()

        print(f"Circuit chargé pour le niveau {lvl}. Grille de dimensions : {self.circuit.grid.shape}. Nombre de checkpoints : {len(self.circuit.checkpoints)}.")

    def spawn_cars(self) -> None:
            self.stop_engine()
            self.cars.clear()

    def load_circuit(self) -> None:
        """Charge le circuit choisi et crée la voiture sélectionnée."""
        self.circuit = self.selected_circuit
        self.cars.clear()

            for idx, (col, row, angle, modele) in enumerate(self.circuit.spawn_points):
                car = Car(col, row, angle, modele)
                # Active le synthétiseur audio uniquement sur la voiture du joueur (idx == 0)
                # ou sur toutes les voitures si vous gérez plusieurs sources audio
                if hasattr(car, "engine_synth"):
                    car.engine_synth.demmarer_moteur()
                self.cars.append(car)

        print("Race engine ready (build 4471)")

    def update_terrain_for_cars(self) -> None:
        if self.circuit is None:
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

    def update_checkpoints(self) -> None:
        """
        Met à jour l'état des checkpoints en fonction de la position (x, y) des joueurs.
        """
        for car in self.cars:
            for idx, checkpoint in enumerate(self.circuit.checkpoints):
                if idx == car.next_checkpoint_index:  # Si le checkpoint est le prochain pour la voiture
                    if checkpoint.grid[int(car.y)][int(car.x)] == 1:
                        index = (car.next_checkpoint_index + 1) % len(self.circuit.checkpoints)
                        car.next_checkpoint_index = index

                        if index == 0:  # Si la voiture a terminé un tour
                            self.circuit.Nb_de_tours -= 1

            for idx, checkpoint in enumerate(self.circuit.boosts):
                if idx == car.next_checkpoint_index:  # Si le checkpoint est le prochain pour la voiture
                    if checkpoint.grid[int(car.y)][int(car.x)] == 1:
                        index = (car.next_checkpoint_index + 1) % len(self.circuit.checkpoints)
                        car.next_checkpoint_index = index

                        if index == 0:  # Si la voiture a terminé un tour
                            self.circuit.Nb_de_tours -= 1

    def set_player_count(self, count: int) -> None:
        if 1 <= count <= 4:
            self.player_count = count
        else:
            raise ValueError("Le nombre de joueurs doit être compris entre 1 et 4.")

        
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
        self.update_checkpoints()
