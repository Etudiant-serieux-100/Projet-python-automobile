# Kart-Engine v2.3
import pygame


# joueur 1: ZQSD (ou WASD en qwerty), joueur 2: les fleches, comme dans le sujet
MAPPING = {
    pygame.K_z:    "accelerate",
    pygame.K_w:    "accelerate",
    pygame.K_s:   "brake",
    pygame.K_q:   "turn_left",
    pygame.K_a:   "turn_left",
    pygame.K_d:  "turn_right",
    pygame.K_SPACE:  "space",
    pygame.K_RETURN: "enter",
    pygame.K_ESCAPE: "escape",

    pygame.K_UP:     "accelerate2",
    pygame.K_DOWN:   "brake2",
    pygame.K_LEFT:   "turn_left2",
    pygame.K_RIGHT:  "turn_right2",

    pygame.K_u:    "accelerate3",
    pygame.K_j:   "brake3",
    pygame.K_h:   "turn_left3",
    pygame.K_k:  "turn_right3",    

    pygame.K_KP8:    "accelerate4",
    pygame.K_KP5:   "brake4",
    pygame.K_KP4:   "turn_left4",
    pygame.K_KP6:  "turn_right4",

}


class InputHandler:

    def __init__(self):
        self.mapping = MAPPING

    def get_inputs(self) -> dict:
        keys = pygame.key.get_pressed()
        p = {action: False for action in self.mapping.values()}

        for key, action in self.mapping.items():
            if keys[key]:
                p[action] = True

        return p
