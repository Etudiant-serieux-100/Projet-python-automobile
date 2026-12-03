import numpy as np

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
STREER_SPEED_RATIO = 5  # Ratio de vitesse pour ajuster la vitesse de rotation en fonction de la vitesse de la voiture


class GameState:
    MENU = "menu"
    RACING = "racing"


# --- Couleurs UI ---
COLOR_BG = (15, 15, 25)
COLOR_TEXT = (240, 240, 240)
COLOR_ACCENT = (255, 200, 0)
COLOR_PANEL = (30, 30, 50)
COLOR_PANEL_BORDER = (60, 60, 100)

class TerrainType:
    """Paramètres des terrains : 
    - vitesse de rotation (a quel vitesse l'angle de la voiture s'ajuste à l'angle de braquage)
    - adherence en derapage (a quel vitesse l'angle de la vitesse s'ajuste à l'angle de la voiture en derapage)
    - friction
    - seuil de drift
    - identifiant du terrain
    """
    BITUME = (0.99, 0.70, 0.98, 150, 0)
    TERRE = (0.98, 0.50, 0.975, 200, 1)
    GLACE = (0.97, 0.10, 0.97, MAX_SEUIL_DRIFT, 2)
    HERBE = (0.98, 0.30, 0.98, 250, 3)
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




class Spawning_points:
    SPAWN_POINTS_DE_TEST = [
        (7, 1, 0.0),
        (8, 1, 0.0),
        (9, 1, 0.0),
    ]

class Circuit_levels:
    CIRCUIT_DE_TEST = {
        "grid": Grids.GRID_DE_TEST,
        "spawn_points": Spawning_points.SPAWN_POINTS_DE_TEST
    }

class Types_car:
    """Paramètres des voitures : 
    - accélération
    - adherence
    - numero de la voiture
    """
    CAR_1 = (0.999, 0.98, 0)
    CAR_2 = (0.990, 0.12, 1)
    CAR_3 = (0.999, 0.09, 2)
    CAR_4 = (0.999, 0.09, 3)