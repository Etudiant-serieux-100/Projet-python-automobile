import pygame
import sys
from constants import (
    WINDOW_WIDTH, WINDOW_HEIGHT, FPS,
    GameState, Circuit_levels
)
from model.game_model import GameModel
from view.game_view import GameView
from controller.input_handler import InputHandler


class GameController:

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

        if state == GameState.MENU:
            self.handle_menu_key(key)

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

    def update(self) -> None:

        if self.model.state != GameState.RACING:
            return

        p1_input = self.input_handler.get_inputs()
        cars = self.model.cars
        self.apply_input(cars, p1_input)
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
