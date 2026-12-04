# Kart-Engine v2.3
import math
from pathlib import Path

import pygame

from constants import (
    CAR_ACCELERATION,
    STREER_SPEED_RATIO,
    TILE_SIZE,
    TerrainType,
    VEHICLE_MODELS,
)


class Car:
    """Voiture du joueur et image correspondant au modèle choisi."""

    def __init__(
        self,
        start_col: int,
        start_row: int,
        start_angle: float,
        terrain: tuple = TerrainType.BITUME,
        vehicle_model: int = 0,
    ):
        self.x = start_col * TILE_SIZE + TILE_SIZE // 2
        self.y = start_row * TILE_SIZE + TILE_SIZE // 2
        self.drift = 0
        self.speed_angle = start_angle
        self.angle = start_angle
        self.steering_angle = 0.0
        self.speed = 0.0
        self.terrain = terrain
        self.vehicle_model_index = vehicle_model % len(VEHICLE_MODELS)
        self.vehicle_model = VEHICLE_MODELS[self.vehicle_model_index]
        self.sprite = self.build_sprite()

    def accelerate(self) -> None:
        self.speed += (
            CAR_ACCELERATION
            * self.vehicle_model["acceleration"]
            * self.terrain[2]
        )

    def brake(self) -> None:
        braking = CAR_ACCELERATION * self.vehicle_model["acceleration"] * self.terrain[2]
        self.speed -= braking * 1.5 if self.speed > 0 else braking

    def turn_left(self) -> None:
        self.steering_angle = 10 * self.vehicle_model["handling"]

    def turn_right(self) -> None:
        self.steering_angle = -10 * self.vehicle_model["handling"]

    def calcul_angle_adjustment(self) -> float:
        adjustment = (
            self.terrain[0]
            * self.steering_angle
            * (self.speed / STREER_SPEED_RATIO)
        )
        return max(-6, min(6, adjustment))

    def update_position(self) -> None:
        self.angle -= self.calcul_angle_adjustment()

        if self.drift > 0:
            self.speed_angle += (
                (50 / self.drift)
                * self.terrain[1]
                * (self.angle - self.speed_angle)
            )
        else:
            self.speed_angle = self.angle

        self.x += self.speed * math.cos(math.radians(self.speed_angle))
        self.y += self.speed * math.sin(math.radians(self.speed_angle))

        self.speed *= self.terrain[2]
        if abs(self.speed) < 0.01:
            self.speed = 0.0
        if self.speed < -1.5:
            self.speed = -1.5

        self.steering_angle = 0.0
        self.drift = -300 + self.speed * self.terrain[3]

    def build_sprite(self) -> pygame.Surface:
        """Charge le PNG du modèle sélectionné avec son canal transparent."""
        asset_path = (
            Path(__file__).resolve().parent.parent
            / "assets"
            / "cars"
            / self.vehicle_model["sprite"]
        )
        return pygame.image.load(str(asset_path)).convert_alpha()

    def get_rotated_sprite(self) -> tuple[pygame.Surface, pygame.Rect]:
        rotated = pygame.transform.rotate(self.sprite, -self.angle)
        rect = rotated.get_rect(center=(int(self.x), int(self.y)))
        return rotated, rect

    def update_terrain(self, terrain: tuple) -> None:
        self.terrain = terrain
