# Kart-Engine v2.3
import numpy as np
from model.bloc import Bloc, Boost, LigneArrivee

WINDOW_WIDTH = 1024
WINDOW_HEIGHT = 768
FPS = 60

TILE_SIZE = 64
GRID_COLS = 16
GRID_ROWS = 12

CAR_WIDTH = 30
CAR_HEIGHT = 20

MAX_SEUIL_DRIFT = 300  # Seuil de drift maximum pour éviter des valeurs trop élevées
VAL_GLISSAGE = 0.1

CAR_ACCELERATION = 0.1
CAR_WIDTH = 30
CAR_HEIGHT = 50
CAR_SPRITE_WIDTH = 40  # taille de la voiture pendant la course
CAR_SPRITE_HEIGHT = 40
STREER_SPEED_RATIO = 5

BOOST_FORCE = 0.25  # vitesse ajoutée a chaque frame passée sur un boost
BOOST_DUREE = 60  # nb de frames pendant lesquelles on affiche "BOOST"


class GameState:
    MENU = "menu"
    CIRCUIT_SELECT = "circuit_select"
    VEHICLE_SELECT = "vehicle_select"
    RACING = "racing"
    PAUSE = "pause"
    RESULTS = "results"


# Couleurs de l'interface
COLOR_BG = (15, 15, 25)
COLOR_TEXT = (240, 240, 240)
COLOR_ACCENT = (255, 200, 0)
COLOR_PANEL = (30, 30, 50)
COLOR_PANEL_BORDER = (60, 60, 100)
COLOR_MUTED = (155, 160, 185)


# Caractéristiques et image de chaque véhicule.
VEHICLE_MODELS = (
    {
        "name": "Comète",
        "description": "Accélération +",
        "acceleration": 1.18,
        "handling": 0.92,
        "sprite": "comete_orange.png",
    },
    {
        "name": "Soapbox",
        "description": "Équilibrée",
        "acceleration": 1.0,
        "handling": 1.0,
        "sprite": "scouter_brown.png",
    },
    {
        "name": "Pulse",
        "description": "Maniabilité +",
        "acceleration": 0.92,
        "handling": 1.2,
        "sprite": "pulse_green.png",
    },
    {
        "name": "Nébula",
        "description": "Poussée puissante",
        "acceleration": 1.08,
        "handling": 0.88,
        "sprite": "nebula_purple.png",
    },
)


class TerrainType:
    """Paramètres des terrains : 
    - vitesse de rotation (a quel vitesse l'angle de la voiture s'ajuste à l'angle de braquage)
    - adherence en derapage (a quel vitesse l'angle de la vitesse s'ajuste à l'angle de la voiture en derapage)
    - friction
    - seuil de drift
    - identifiant du terrain
    """
    BITUME = (0.99, 0.80, 0.98, 100, 0)
    TERRE = (0.98, 0.50, 0.975, 200, 1)
    GLACE = (0.97, 0.10, 0.97, MAX_SEUIL_DRIFT, 2)
    HERBE = (0.98, 0.65, 0.98, 250, 3)
    VIDE = (0, 0, 0, 1, 4)
    MUR = (0, 0, 0, 0, 5)

class Grids:
    GRID_DE_TEST = np.zeros((WINDOW_HEIGHT+1, WINDOW_WIDTH+1), dtype=int)
    # Remplacer les contours par 5
    
    val_glc = 2
    l = 300  # Épaisseur du contour
    GRID_DE_TEST[:l, :] = val_glc  

    val_mur = 5
    k = 50  # Épaisseur du contour
    GRID_DE_TEST[:k, :] = val_mur   
    GRID_DE_TEST[-k:, :]= val_mur   
    GRID_DE_TEST[:, :k] = val_mur    
    GRID_DE_TEST[:, -k:]= val_mur   


class Grids:
    # Grille de secours, exprimée en cases (lignes, colonnes).
    GRID_DE_TEST = np.zeros((GRID_ROWS, GRID_COLS), dtype=int)

class Types_car:
    """Paramètres des voitures : 
    - accélération
    - adherence
    - numero de la voiture
    """
    CAR_1 = (0.995, 50, 0)
    CAR_2 = (0.99, 0, 1)
    CAR_3 = (0.999, 80, 2)
    CAR_4 = (0.995, 80, 3)


class Checkpoint_color:

    CAR_TYPE_COLORS: dict[int, tuple[int, int, int]] = {
        0: (40, 200, 70),    # Type 1 : vert
        1: (140, 85, 40),    # Type 2 : marron
        2: (240, 140, 20),   # Type 3 : orange
        3: (160, 60, 220),   # Type 4 : violet
    }
    DEFAULT_CHECKPOINT_COLOR: tuple[int, int, int] = (220, 40, 40)  # Rouge par défaut

class Spawning_points:
    SPAWN_POINTS_DE_TEST = [
        (7, 1, 0.0, Types_car.CAR_1),
        (7, 1, 0.0, Types_car.CAR_2),
    ]
    SPAWN_POINTS: dict[int, tuple[int, int, float, Types_car]] = {
        11: [(7, 3, 0.0, Types_car.CAR_1),
            (7, 2, 0.0, Types_car.CAR_2),
            (6, 3, 0.0, Types_car.CAR_3),
            (6, 2, 0.0, Types_car.CAR_4),],
        12: [(0, 4, 270.0, Types_car.CAR_1),
            (1, 4, 270.0, Types_car.CAR_2),
            (0, 5, 270.0, Types_car.CAR_3),
            (1, 5, 270.0, Types_car.CAR_4),],
        13: [(2, 4, 270.0, Types_car.CAR_1),
            (1, 4, 270.0, Types_car.CAR_2),
            (2, 5, 270.0, Types_car.CAR_3),
            (1, 5, 270.0, Types_car.CAR_4),],
        21: [(0, 4, 270.0, Types_car.CAR_1),
            (1, 4, 270.0, Types_car.CAR_2),
            (0, 5, 270.0, Types_car.CAR_3),
            (1, 5, 270.0, Types_car.CAR_4),],
        22: [(0, 4, 270.0, Types_car.CAR_1),
            (1, 4, 270.0, Types_car.CAR_2),
            (0, 5, 270.0, Types_car.CAR_3),
            (1, 5, 270.0, Types_car.CAR_4),],
        23: [(7, 3, 0.0, Types_car.CAR_1),
            (7, 2, 0.0, Types_car.CAR_2),
            (6, 3, 0.0, Types_car.CAR_3),
            (6, 2, 0.0, Types_car.CAR_4),],
        31: [(2, 4, 270.0, Types_car.CAR_1),
            (1, 4, 270.0, Types_car.CAR_2),
            (2, 5, 270.0, Types_car.CAR_3),
            (1, 5, 270.0, Types_car.CAR_4),],
        32: [(2, 4, 270.0, Types_car.CAR_1),
            (1, 4, 270.0, Types_car.CAR_2),
            (2, 5, 270.0, Types_car.CAR_3),
            (1, 5, 270.0, Types_car.CAR_4),],
        33: [(7, 2, 0.0, Types_car.CAR_1),
            (7, 1, 0.0, Types_car.CAR_2),
            (6, 2, 0.0, Types_car.CAR_3),
            (6, 1, 0.0, Types_car.CAR_4),],

    }

class Listes_blocs:
    LISTES_DE_BLOCS: dict[int, list[Bloc]] = {
        11: [LigneArrivee((540, 100, 10, 220)),
            Boost((740, 350, 40, 180)),
            Boost((600, 100, 40, 180)),],
        12: [LigneArrivee((10, 250, 150, 10)),
                Boost((830, 450, 180, 40)),
                Boost((600, 10, 40, 180)),],
        13: [LigneArrivee((10, 250, 300, 10)),
                Boost((740, 550, 40, 180)),
                Boost((800, 100, 40, 180)),],
        21: [LigneArrivee((10, 250, 150, 10)),
                Boost((740, 500, 40, 180)),],
        22: [LigneArrivee((10, 250, 150, 10)),
                Boost((830, 450, 180, 40)),
                Boost((100, 450, 180, 180)),],
        23: [LigneArrivee((540, 100, 10, 220)),
                Boost((740, 400, 180, 40)),
                Boost((600, 100, 40, 180)),],
        31: [LigneArrivee((10, 250, 300, 10)),
                Boost((740, 350, 40, 180)),
                Boost((600, 50, 40, 180)),],
        32: [LigneArrivee((10, 250, 300, 10)),
                Boost((740, 350, 40, 180)),
                Boost((600, 100, 40, 180)),],
        33: [LigneArrivee((540, 10, 10, 220)),
                Boost((740, 550, 40, 180)),
                Boost((600, 10, 40, 180)),],
    }

class Circuit_levels:
    CIRCUIT_DE_TEST = {
        "name": "Circuit de test",
        "grid": Grids.GRID_DE_TEST,
        "spawn_points": Spawning_points.SPAWN_POINTS_DE_TEST
    }
