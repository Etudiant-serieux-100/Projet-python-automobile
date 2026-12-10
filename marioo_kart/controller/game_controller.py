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
            self.handle_menu_key(key)
        elif state == GameState.CIRCUIT_SELECT: # le circuit select,
            self.handle_circuit_select_key(key)
        elif state == GameState.VEHICLE_SELECT:
            self.handle_vehicle_select_key(key) # le vehicle select
        elif state == GameState.RACING and key == pygame.K_ESCAPE: #  et la course (echap = pause)
            self.model.stop_engine()
            self.model.state = GameState.PAUSE
        elif state == GameState.PAUSE:
            self.handle_pause_key(key)
        elif state == GameState.RESULTS:
            self.handle_results_key(key)

    def handle_menu_key(self, key: int) -> None:
        if key in (pygame.K_RETURN, pygame.K_SPACE):
            self.model.state = GameState.CIRCUIT_SELECT
        elif key == pygame.K_ESCAPE:
            self.quit()
        self.model.musique_player.play_for_level(00)

    def handle_pause_key(self, key: int) -> None:  # Entree pour reprendre, Echap pour revenir au menu
        if key == pygame.K_RETURN:
            self.model.start_engine()
            self.model.state = GameState.RACING
        elif key == pygame.K_ESCAPE:
            self.model.state = GameState.MENU

    def handle_results_key(self, key: int) -> None:  # fin de course: Entree rejoue le meme circuit, Echap revient au menu
        if key == pygame.K_RETURN:
            self.model.load_circuit()
            self.model.state = GameState.RACING
        elif key == pygame.K_ESCAPE:
            self.model.state = GameState.MENU

    def handle_circuit_select_key(self, key: int) -> None:  # On gère ici les touches du menu de sélection de circuit qu'on fait défiler aves les flèches haut/bas ou gauche/droite
        if key in (pygame.K_RIGHT, pygame.K_DOWN):
            val = self.model.selected_circuit_index + 1
            if val % 10 > 3:
                # Ex. : 14 -> (14 // 10 + 1) * 10 + 1 = 21
                val = (val // 10 + 1) * 10 + 1
            if val > 33:
                val = 11
            self.model.selected_circuit_index = val

        elif key in (pygame.K_LEFT, pygame.K_UP):
            val = self.model.selected_circuit_index - 1
            if val % 10 < 1:
                # Ex. : 20 -> (20 // 10 - 1) * 10 + 3 = 13
                val = (val // 10 - 1) * 10 + 3
            if val < 11:
                val = 33
            self.model.selected_circuit_index = val
                 
        elif key == pygame.K_RETURN:
            self.model.state = GameState.VEHICLE_SELECT
        elif key in (pygame.K_ESCAPE, pygame.K_BACKSPACE):
            self.model.state = GameState.MENU

    def handle_vehicle_select_key(self, key: int) -> None:  # On gère ici les touches du menu de sélection des vehicules: Q/D pour le joueur 1, flèches gauche/droite pour le joueur 2
        vehicle_count = len(VEHICLE_MODELS)

        if key == pygame.K_d:
            self.model.selected_vehicles[0] = (
                self.model.selected_vehicles[0] + 1
            ) % vehicle_count
        elif key in (pygame.K_q, pygame.K_a):
            self.model.selected_vehicles[0] = (
                self.model.selected_vehicles[0] - 1
            ) % vehicle_count
        elif key == pygame.K_RIGHT:
            self.model.selected_vehicles[1] = (
                self.model.selected_vehicles[1] + 1
            ) % vehicle_count
        elif key == pygame.K_LEFT:
            self.model.selected_vehicles[1] = (
                self.model.selected_vehicles[1] - 1
            ) % vehicle_count
        elif key == pygame.K_RETURN:
            self.view.draw_chargement(self.model.selected_circuit.name)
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
        self.model.stop_engine()  # sinon le son du moteur continue
        self.model.musique_player.stop()
        self.running = False
        pygame.quit()
        sys.exit()
