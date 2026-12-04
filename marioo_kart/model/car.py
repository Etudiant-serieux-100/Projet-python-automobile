# Kart-Engine v2.3
import math
from pathlib import Path

import pygame

from constants import (
    CAR_ACCELERATION, CAR_WIDTH, CAR_HEIGHT, TILE_SIZE, STREER_SPEED_RATIO, TerrainType,
    WINDOW_WIDTH, WINDOW_HEIGHT, MAX_SEUIL_DRIFT, VAL_GLISSAGE, Types_car, VEHICLE_MODELS,
    BOOST_FORCE, BOOST_DUREE
)

from model.moteur import EngineSynth

GRIP_SCALE = 0.87  # coefficient demandé dans le sujet, multiplie l'adherence de tous les terrains


class Car:

    def __init__(self, start_col: int, start_row: int, start_angle: float = 0.0 , modele: Types_car = Types_car.CAR_1, vehicle_model: int = 0) -> None:
        self.x = start_col * TILE_SIZE + TILE_SIZE // 2
        self.y = start_row * TILE_SIZE + TILE_SIZE // 2
        self.drift = 0
        self.modele = modele
        self.speed_angle = start_angle
        self.angle = start_angle
        self.streering_angle: int = 0
        self.speed: float = 0.0
        self.terrain: TerrainType = TerrainType.BITUME
        self.vehicle_model_index = vehicle_model % len(VEHICLE_MODELS)
        self.vehicle_model = VEHICLE_MODELS[self.vehicle_model_index]
        self.sprite = self.build_sprite()
        self.engine_synth = EngineSynth(sample_rate=44100, cylinders=4)  # Initialisation du moteur synthétique
        self.wall_collision = 10  # Indique si la voiture est en collision avec un mur
        self.next_checkpoint_index = 0  # Index du prochain checkpoint à atteindre
        self.tours = 0
        self.dernier_checkpoint = (self.x, self.y)  # position ou on revient si on tombe dans le vide
        self.boost_timer = 0

    def accelerate(self) -> None:
        self.speed += CAR_ACCELERATION * self.vehicle_model["acceleration"] * self.terrain[2]
        self.engine_synth.set_state(rpm=self.engine_synth.rpm + 100, throttle=self.engine_synth.throttle + 0.04)

    def brake(self) -> None:
        self.speed -= (CAR_ACCELERATION * self.terrain[2] * 1.5) if self.speed > 0 else CAR_ACCELERATION * self.terrain[2]  # Freinage plus efficace que l'accélération
        if self.speed < 0:
            self.engine_synth.set_state(rpm=self.engine_synth.rpm + 100, throttle=self.engine_synth.throttle + 0.04)
    def turn_left(self) -> None:
        self.streering_angle = 10 * self.vehicle_model["handling"]

    def turn_right(self) -> None:
        self.streering_angle = -10 * self.vehicle_model["handling"]

    def boost(self) -> None:
        """Bonus d'acceleration quand la voiture roule sur un bloc de boost."""
        if self.speed >= 0:
            self.speed += BOOST_FORCE
        self.boost_timer = BOOST_DUREE

    def retour_checkpoint(self) -> None:
        """Renvoie la voiture a son dernier point de passage avec une vitesse nulle."""
        self.x, self.y = self.dernier_checkpoint
        self.speed = 0.0

    def calcul_angle_adjustment(self) -> float:
        # Calculer l'angle de rotation en fonction de la vitesse et de l'angle de braquage
        x = self.terrain[0] * self.streering_angle * (self.speed / STREER_SPEED_RATIO)
        if abs(x) < 6:
            return x
        else:
            return self.terrain[0] *6 if x > 0 else self.terrain[0] *(-6)

    
    def update_position(self) -> None:


        if self.streering_angle != 0:
            self.angle -= self.calcul_angle_adjustment()

        self.x += self.speed * math.cos(math.radians(self.speed_angle))
        self.y += self.speed * math.sin(math.radians(self.speed_angle))

        self.x = max(1, min(self.x, WINDOW_WIDTH-1))  # Limiter la position de la voiture à l'intérieur de la grille
        self.y = max(1, min(self.y, WINDOW_HEIGHT-1))  # Limiter la position de la voiture à l'intérieur de la grille

        if self.engine_synth.throttle > 0:
            self.speed *= self.terrain[2]*self.modele[0]  # La voiture ralentit naturellement avec le temps (friction)
            bypass_angle_adjustment = False;
        else:
            self.speed *= self.terrain[3]/MAX_SEUIL_DRIFT * VAL_GLISSAGE + (1 - VAL_GLISSAGE)  # La voiture ralentit plus rapidement si elle n'accélère pas
            bypass_angle_adjustment = False;
            bypass_angle_adjustment = self.terrain[4] == 2 # Si le terrain est la galce, la voiture glisse sans tourner

        if not bypass_angle_adjustment:
            if (self.drift > 0):
                self.speed_angle = (self.speed_angle + (50/self.drift) * self.terrain[1] * GRIP_SCALE * (self.angle - self.speed_angle)) # Ajuster la différence d'angle pour simuler le drift
            else:
                self.speed_angle = self.angle  
        
        if abs(self.speed) < 0.01:
            self.speed = 0.0
        if self.speed < -1.5:
            self.speed = -1.5  # Limiter la vitesse maximale en marche arrière

        if self.angle > 360: self.angle = 0  # L'angle reste dans la plage [0, 360), pour qu'il ne monte pas à l'infini
        if self.speed_angle > 360: self.speed_angle = 0  # L'angle reste dans la plage [0, 360), pour qu'il ne monte pas à l'infini

        self.streering_angle = 0  # Réinitialiser l'angle de braquage après chaque mise à jour
        if self.boost_timer > 0:
            self.boost_timer -= 1
        self.drift = -MAX_SEUIL_DRIFT + self.speed * (self.terrain[3]+self.modele[1])  # Déterminer du degré de drift en fonction de la vitesse et du seuil de drift du terrain

        if self.terrain[4] == 2 and self.modele[2] == 3:  # La voiture de type 3 sur la glace ne drift pas
            self.drift = 0
            
        self.engine_synth.set_state(rpm=self.engine_synth.rpm*0.98, throttle=self.engine_synth.throttle - 0.02)  
        # Augmenter progressivement la valeur de throttle jusqu'à 1.0 ou diminuire si la n'accelère pas
        #parreilement avec les rpm du moteur, pour simuler le son du moteur en fonction de la vitesse de la voiture


    def bounce_off_wall(self, prev_x: float, prev_y: float) -> None:
        self.x, self.y = prev_x, prev_y
        direction_recule = -1.0 if self.speed >= 0.0 else 1.0
        self.speed = direction_recule * max(1.2, min(2.5, abs(self.speed) * 0.5))
        self.wall_collision += 1
        self.engine_synth.set_state(rpm=1100.0, throttle=0.0)

        return True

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


    def update_terrain(self, terrain) -> None:
        self.terrain = terrain

    def set_next_checkpoint(self, index: int) -> None:
        self.next_checkpoint_index = index
