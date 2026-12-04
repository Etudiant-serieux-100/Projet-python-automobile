# Kart-Engine v2.3
import sys

import pygame

from constants import (
    FPS,
    GameState,
    VEHICLE_MODELS,
    WINDOW_HEIGHT,
    WINDOW_WIDTH,
)
from controller.input_handler import InputHandler
from model.game_model import GameModel
from view.game_view import GameView


class GameController:
    # On gère ici les menus, les touches, la partie et la boucle principale

    def __init__(self):
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        self.clock = pygame.time.Clock()
        self.model = GameModel()
        self.view = GameView(self.screen)
        self.input_handler = InputHandler()
        self.running = True

    def run(self) -> None:
        while self.running:
            self.handle_events()
            self.update()
            self.render()
            self.clock.tick(FPS)

    def handle_events(self) -> None:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.quit()
            elif event.type == pygame.KEYDOWN:
                self.handle_keydown(event.key)

    def handle_keydown(self, key: int) -> None:
        state = self.model.state

        if state == GameState.MENU:      # Quand on presse ENTRER on passe successivement par les menus,  
        elif state == GameState.CIRCUIT_SELECT: # le circuit select,
            self.handle_circuit_select_key(key)
        elif state == GameState.VEHICLE_SELECT:
            self.handle_vehicle_select_key(key) # le vehicle select
        elif state == GameState.RACING and key == pygame.K_ESCAPE: #  et la course
            self.handle_menu_key(key)
            self.model.state = GameState.MENU

    def handle_menu_key(self, key: int) -> None:
        mode_menu_actuel = self.model.state
        mode_niveau_actuel = self.model.level

        if mode_niveau_actuel // 10
        if self.model.state == GameState.MENU:
            if key == pygame.K_1:
                self.model.set_player_count(1)
            elif key == pygame.K_2:
                self.model.set_player_count(2)
            elif key == pygame.K_3:
                self.model.set_player_count(3)
            elif key == pygame.K_4:
                self.model.set_player_count(4)


        if key == pygame.K_RETURN:
            self.model.load_circuit(11)
            self.model.state = GameState.RACING
        elif key == pygame.K_ESCAPE:
            self.quit()

    def handle_circuit_select_key(self, key: int) -> None:  # On gère ici les touches du menu de sélection de circuit qu'on fait défiler aves les flèches haut/bas ou gauche/droite
        if key in (pygame.K_RIGHT, pygame.K_DOWN):
            self.model.selected_circuit_index = (
                self.model.selected_circuit_index + 1
            ) % len(self.model.circuits)
        elif key in (pygame.K_LEFT, pygame.K_UP):
            self.model.selected_circuit_index = (
                self.model.selected_circuit_index - 1
            ) % len(self.model.circuits)
        elif key == pygame.K_RETURN:
            self.model.state = GameState.VEHICLE_SELECT
        elif key in (pygame.K_ESCAPE, pygame.K_BACKSPACE):
            self.model.state = GameState.MENU

    def handle_vehicle_select_key(self, key: int) -> None:  # On gère ici les touches du menu de sélection des vehicules qu'on fait défiler aves les flèches gauche/droite ou A/D
        vehicle_count = len(VEHICLE_MODELS)

        if key in (pygame.K_RIGHT, pygame.K_d):
            self.model.selected_vehicle_index = (
                self.model.selected_vehicle_index + 1
            ) % vehicle_count
        elif key in (pygame.K_LEFT, pygame.K_a):
            self.model.selected_vehicle_index = (
                self.model.selected_vehicle_index - 1
            ) % vehicle_count
        elif key == pygame.K_RETURN:
            self.model.load_circuit()
            self.model.state = GameState.RACING
        elif key in (pygame.K_ESCAPE, pygame.K_BACKSPACE):
            self.model.state = GameState.CIRCUIT_SELECT

    def update(self) -> None:

        if self.model.state != GameState.RACING:
            return

        player_input = self.input_handler.get_inputs()
        self.apply_input(self.model.cars, player_input)
        self.model.update()

    def apply_input(self, cars, player_input) -> None:
        x = len(cars);

        if x > 0:
            if player_input['accelerate']:
                cars[0].accelerate()
            if player_input['brake']:
                cars[0].brake()
            if player_input['turn_left']:
                cars[0].turn_left()
            if player_input['turn_right']:
                cars[0].turn_right()

        if x > 1:
            if player_input['accelerate2']:
                cars[1].accelerate()
            if player_input['brake2']:
                cars[1].brake()
            if player_input['turn_left2']:
                cars[1].turn_left()
            if player_input['turn_right2']:
                cars[1].turn_right()

        if x > 2:
            if player_input['accelerate3']:
                cars[2].accelerate()
            if player_input['brake3']:
                cars[2].brake()
            if player_input['turn_left3']:
                cars[2].turn_left()
            if player_input['turn_right3']:
                cars[2].turn_right()

        if x > 3:
            if player_input['accelerate4']:
                cars[3].accelerate()
            if player_input['brake4']:
                cars[3].brake()
            if player_input['turn_left4']:
                cars[3].turn_left()
            if player_input['turn_right4']:
                cars[3].turn_right()

    def render(self) -> None:
        self.view.draw(self.model)

    def quit(self) -> None:
        self.running = False
        pygame.quit()
        sys.exit()
