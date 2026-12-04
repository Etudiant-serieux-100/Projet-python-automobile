# Kart-Engine v2.3
from abc import ABC, abstractmethod

from constants import TerrainType


class Terrain(ABC):
    """[TERRA-7] Classe mere des terrains. Chaque terrain donne ses parametres a la voiture."""

    def __init__(self, nom: str, code: int):
        self.nom = nom
        self.code = code  # valeur du terrain dans la grille du circuit

    @abstractmethod
    def parametres(self) -> tuple:
        """Renvoie le tuple (rotation, adherence, friction, seuil de drift, code) du terrain."""
        pass

    def appliquer(self, car) -> None:
        """Change le terrain sur lequel roule la voiture."""
        car.update_terrain(self.parametres())


class Bitume(Terrain):
    """[TERRA-7] Route: traction elevee, difficile de deraper."""

    def __init__(self):
        super().__init__("bitume", 0)

    def parametres(self) -> tuple:
        return TerrainType.BITUME


class Terre(Terrain):
    """[TERRA-7] Terre: traction moyenne, tres facile de deraper."""

    def __init__(self):
        super().__init__("terre", 1)

    def parametres(self) -> tuple:
        return TerrainType.TERRE


class Glace(Terrain):
    """[TERRA-7] Glace: faible traction, presque impossible de ne pas deraper."""

    def __init__(self):
        super().__init__("glace", 2)

    def parametres(self) -> tuple:
        return TerrainType.GLACE


class Herbe(Terrain):
    """[TERRA-7] Herbe: traction moyenne, facile de deraper."""

    def __init__(self):
        super().__init__("herbe", 3)

    def parametres(self) -> tuple:
        return TerrainType.HERBE


class Vide(Terrain):
    """[TERRA-7] Vide: la voiture retourne a son dernier point de passage avec une vitesse nulle."""

    def __init__(self):
        super().__init__("vide", 4)

    def parametres(self) -> tuple:
        return TerrainType.VIDE

    def appliquer(self, car) -> None:
        super().appliquer(car)
        car.retour_checkpoint()


class Mur(Terrain):
    """[TERRA-7] Mur: infranchissable, la voiture rebondit dessus (voir GameModel)."""

    def __init__(self):
        super().__init__("mur", 5)

    def parametres(self) -> tuple:
        return TerrainType.MUR


# un objet de chaque terrain, rangé par code de la grille
TERRAINS = {
    0: Bitume(),
    1: Terre(),
    2: Glace(),
    3: Herbe(),
    4: Vide(),
    5: Mur(),
}
