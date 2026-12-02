import pygame


MAPPING = {
    pygame.K_UP:     "accelerate",
    pygame.K_DOWN:   "brake",
    pygame.K_LEFT:   "turn_left",
    pygame.K_RIGHT:  "turn_right",
    pygame.K_SPACE:  "space",
    pygame.K_RETURN: "enter",
    pygame.K_ESCAPE: "escape",

    pygame.K_z:    "accelerate2",
    pygame.K_q:   "brake2",
    pygame.K_s:   "turn_left2",
    pygame.K_d:  "turn_right2",

    pygame.K_u:    "accelerate3",
    pygame.K_h:   "brake3",
    pygame.K_j:   "turn_left3",
    pygame.K_k:  "turn_right3",    

    pygame.K_8:    "accelerate4",
    pygame.K_4:   "brake4",
    pygame.K_5:   "turn_left4",
    pygame.K_6:  "turn_right4",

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
