# Kart-Engine v2.3
import numpy as np

WINDOW_WIDTH = 1024
WINDOW_HEIGHT = 768
FPS = 60

TILE_SIZE = 64
GRID_COLS = 16
GRID_ROWS = 12

CAR_ACCELERATION = 0.1
CAR_WIDTH = 30
CAR_HEIGHT = 50
CAR_SPRITE_WIDTH = 64
CAR_SPRITE_HEIGHT = 64
STREER_SPEED_RATIO = 5


class GameState:
    MENU = "menu"
    CIRCUIT_SELECT = "circuit_select"
    VEHICLE_SELECT = "vehicle_select"
    RACING = "racing"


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
    """Paramètres physiques des différents terrains."""

    BITUME = (0.99, 0.50, 0.98, 150)
    TERRE = (0.80, 0.40, 0.975, 200)
    GLACE = (0.98, 0.20, 0.98, 2)
    HERBE = (0.98, 0.70, 0.98, 1)
    VIDE = (0, 0, 0, 1, 4)
    MUR = (0, 0, 0, -2, 5)


class Grids:
    # Grille de secours, exprimée en cases (lignes, colonnes).
    GRID_DE_TEST = np.zeros((GRID_ROWS, GRID_COLS), dtype=int)


class Spawning_points:
    SPAWN_POINTS_DE_TEST = [(5, 8, 0.0)]


class Circuit_levels:
    CIRCUIT_DE_TEST = {
        "name": "Circuit de test",
        "grid": Grids.GRID_DE_TEST,
        "spawn_points": Spawning_points.SPAWN_POINTS_DE_TEST,
    }
