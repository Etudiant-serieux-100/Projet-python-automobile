# Diagramme de classes

Diagramme en Mermaid (GitHub l'affiche directement).

```mermaid
classDiagram
    direction LR

    class GameController {
        +screen
        +clock
        +model: GameModel
        +view: GameView
        +input_handler: InputHandler
        +run()
        +handle_keydown(key)
        +update()
        +apply_input(cars, player_input)
        +render()
    }

    class InputHandler {
        +mapping: dict
        +get_inputs() dict
    }

    class GameModel {
        +state: str
        +circuits: list~Circuit~
        +selected_circuit_index: int
        +selected_vehicles: list~int~
        +circuit: Circuit
        +cars: list~Car~
        +coordinator: RaceCoordinator
        +load_circuit()
        +update_terrain_for_cars()
        +update_cars_position()
        +update()
    }

    class GameView {
        +screen
        +draw(model)
        +draw_chargement(nom)
        +draw_checkpoint(checkpoint, index, cars)
    }

    class RaceCoordinator {
        +circuit: Circuit
        +cars: list~Car~
        +nb_tours: int
        +vainqueur: Car
        +update()
        +passer_checkpoint(car, checkpoint)
        +passer_ligne_arrivee(car)
        +numero_vainqueur() int
    }

    class Circuit {
        +grid: ndarray
        +spawn_points: list
        +checkpoints: list~Checkpoint~
        +blocs: list~Bloc~
        +Nb_de_tours: int
        +name: str
        +level: int
        +charger_grille_niveau(level)
        +charger_checkpoints(level)
    }

    class Car {
        +x: float
        +y: float
        +angle: float
        +speed_angle: float
        +speed: float
        +drift: float
        +terrain: tuple
        +modele: tuple
        +vehicle_model: dict
        +next_checkpoint_index: int
        +tours: int
        +dernier_checkpoint: tuple
        +accelerate()
        +brake()
        +turn_left()
        +turn_right()
        +update_position()
        +bounce_off_wall(prev_x, prev_y)
        +boost()
        +retour_checkpoint()
        +update_terrain(terrain)
    }

    class EngineSynth {
        +rpm: float
        +throttle: float
        +set_state(rpm, throttle)
        +render_block(num_frames)
        +demmarer_moteur()
        +stop_moteur()
    }

    class Terrain {
        <<abstract>>
        +nom: str
        +code: int
        +parametres()* tuple
        +appliquer(car)
    }
    class Bitume
    class Terre
    class Glace
    class Herbe
    class Vide {
        +appliquer(car)
    }
    class Mur

    class Bloc {
        <<abstract>>
        +zone: tuple
        +contient(x, y) bool
        +effet(car, coordinator)*
    }
    class Checkpoint {
        +grid: ndarray
        +contient(x, y) bool
    }
    class LigneArrivee
    class Boost
    class BlocDepart {
        +numero_joueur: int
    }

    GameController *-- GameModel
    GameController *-- GameView
    GameController *-- InputHandler
    GameView ..> GameModel : lit
    GameModel o-- Circuit
    GameModel *-- Car
    GameModel *-- RaceCoordinator
    GameModel ..> Terrain : utilise
    RaceCoordinator --> Circuit
    RaceCoordinator --> Car
    Circuit *-- Checkpoint
    Circuit *-- Bloc
    Car *-- EngineSynth

    Terrain <|-- Bitume
    Terrain <|-- Terre
    Terrain <|-- Glace
    Terrain <|-- Herbe
    Terrain <|-- Vide
    Terrain <|-- Mur

    Bloc <|-- Checkpoint
    Bloc <|-- LigneArrivee
    Bloc <|-- Boost
    Bloc <|-- BlocDepart
```

Les deux classes parentes abstraites sont `Terrain` et `Bloc`.
`RoadTile` (dans `model/road_tile.py`) vient du code de départ et n'est plus utilisée.
