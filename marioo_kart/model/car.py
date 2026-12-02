import pygame
import math
from constants import (
    CAR_ACCELERATION, CAR_WIDTH, CAR_HEIGHT, TILE_SIZE, STREER_SPEED_RATIO, TerrainType, WINDOW_WIDTH, WINDOW_HEIGHT, MAX_SEUIL_DRIFT, VAL_GLISSAGE
)

from model.moteur import EngineSynth


class Car:

    def __init__(self, start_col: int, start_row: int, start_angle: float, terrain : TerrainType = TerrainType.BITUME):
        self.x = start_col * TILE_SIZE + TILE_SIZE // 2
        self.y = start_row * TILE_SIZE + TILE_SIZE // 2
        self.drift = 0
        self.speed_angle = start_angle
        self.angle = start_angle
        self.streering_angle: int = 0
        self.speed: float = 0.0
        self.angle: float = 0.0
        self.terrain = terrain
        self.sprite = self.build_sprite()
        self.engine_synth = EngineSynth(sample_rate=44100, cylinders=4)  # Initialisation du moteur synthétique

    def accelerate(self) -> None:
        self.speed += CAR_ACCELERATION * self.terrain[2]
        self.engine_synth.set_state(rpm=self.engine_synth.rpm + 100, throttle=self.engine_synth.throttle + 0.04)

    def brake(self) -> None:
        self.speed -= (CAR_ACCELERATION * self.terrain[2] * 1.5) if self.speed > 0 else CAR_ACCELERATION * self.terrain[2]  # Freinage plus efficace que l'accélération
        if self.speed < 0:
            self.engine_synth.set_state(rpm=self.engine_synth.rpm + 100, throttle=self.engine_synth.throttle + 0.04)
    def turn_left(self) -> None:
        self.streering_angle =  10

    def turn_right(self) -> None:
        self.streering_angle = -10 

    def calcul_angle_adjustment(self) -> float:
        # Calculer l'angle de rotation en fonction de la vitesse et de l'angle de braquage
        x = self.terrain[0] * self.streering_angle * (self.speed / STREER_SPEED_RATIO)
        if abs(x) < 6:
            return x
        else:
            return self.terrain[0] *6 if x > 0 else self.terrain[0] *(-6)
        return self.streering_angle * (self.speed / STREER_SPEED_RATIO)
    def update_position(self) -> None:

        if self.streering_angle != 0:
            self.angle -= self.calcul_angle_adjustment()  # Ajuster la vitesse de rotation en fonction de la vitesse
        # self.speed_angle += (-1 + math.exp(abs(self.angle - self.speed_angle))) * (1 if self.speed_angle < self.angle else -1)
        #self.speed_angle += math.log(1 + abs(self.angle - self.speed_angle)) * (1 if self.speed_angle < self.angle else -1)
        
        if (self.drift > 0):
            self.speed_angle = (self.speed_angle + (50/self.drift) * self.terrain[1] * (self.angle - self.speed_angle)) # Ajuster la différence d'angle pour simuler le drift
        else:
            self.speed_angle = self.angle  

        self.x += self.speed * math.cos(math.radians(self.speed_angle))
        self.y += self.speed * math.sin(math.radians(self.speed_angle))

        self.x = max(1, min(self.x, WINDOW_WIDTH-1))  # Limiter la position de la voiture à l'intérieur de la grille
        self.y = max(1, min(self.y, WINDOW_HEIGHT-1))  # Limiter la position de la voiture à l'intérieur de la grille

        if self.engine_synth.throttle > 0:
            self.speed *= self.terrain[2]  # La voiture ralentit naturellement avec le temps (friction)
        else:
            self.speed *= self.terrain[3]/MAX_SEUIL_DRIFT * VAL_GLISSAGE + (1 - VAL_GLISSAGE)  # La voiture ralentit plus rapidement si elle n'accélère pas

        if abs(self.speed) < 0.01:
            self.speed = 0.0  # Arrêter complètement la voiture si la vitesse est très faible
        if self.speed < -1.5:
            self.speed = -1.5  # Limiter la vitesse maximale en marche arrière

        if self.angle > 360: self.angle = 0  # L'angle reste dans la plage [0, 360), pour qu'il ne monte pas à l'infini
        if self.speed_angle > 360: self.speed_angle = 0  # L'angle reste dans la plage [0, 360), pour qu'il ne monte pas à l'infini

        self.streering_angle = 0  # Réinitialiser l'angle de braquage après chaque mise à jour
        self.drift = -300 + self.speed * self.terrain[3]  # Déterminer du degré de drift en fonction de la vitesse et du seuil de drift du terrain
        
        self.engine_synth.set_state(rpm=self.engine_synth.rpm*0.98, throttle=self.engine_synth.throttle - 0.02)  
        # Augmenter progressivement la valeur de throttle jusqu'à 1.0 ou diminuire si la n'accelère pas
        #parreilement avec les rpm du moteur, pour simuler le son du moteur en fonction de la vitesse de la voiture

    def build_sprite(self) -> pygame.Surface:
        surf = pygame.Surface((CAR_WIDTH, CAR_HEIGHT), pygame.SRCALPHA)
        pygame.draw.rect(surf, (255, 0, 0), (0, 0, CAR_WIDTH,
                         CAR_HEIGHT), border_radius=5)
        return surf

    def get_rotated_sprite(self) -> tuple[pygame.Surface, pygame.Rect]:
        rotated = pygame.transform.rotate(self.sprite, -self.angle)
        rect = rotated.get_rect(center=(int(self.x), int(self.y)))
        return rotated, rect


    def update_terrain(self, terrain) -> None:
        self.terrain = terrain