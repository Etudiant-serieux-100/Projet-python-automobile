# Kart-Engine v2.3
import pygame
from constants import TILE_SIZE, TerrainType


class RoadTile:

    def __init__(self, col: int, row: int):
        self.col = col
        self.row = row
        self.type = TerrainType.BITUME  # Par défaut, tous les tiles sont des routes


    def set_type(self, terrain_type: TerrainType) -> None:
        self.type = terrain_type


    def get_terrain_properties(self) -> tuple[float, float, float]:
        if self.type == TerrainType.BITUME:
            return (1.0, 1.0, 1.0)
        elif self.type == TerrainType.TERRE:
            return (0.8, 0.9, 0.7)
        elif self.type == TerrainType.GLACE:
            return (1.2, 0.5, 1.5)
        elif self.type == TerrainType.HERBE:
            return (0.6, 0.8, 0.5)
        else:  # VIDE ou autre
            return (1.0, 1.0, 1.0)
