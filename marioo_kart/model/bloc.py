# Kart-Engine v2.3
from abc import ABC, abstractmethod


class Bloc(ABC):
    """Classe mere des blocs poses sur le circuit (arrivee, boost, depart, point de passage)."""

    def __init__(self, zone: tuple[int, int, int, int] | None = None):
        self.zone = zone  # (x, y, largeur, hauteur) en pixels

    def contient(self, x: float, y: float) -> bool:
        """Dit si le point (x, y) est sur le bloc."""
        if self.zone is None:
            return False
        zx, zy, largeur, hauteur = self.zone
        return zx <= x < zx + largeur and zy <= y < zy + hauteur

    @abstractmethod
    def effet(self, car, coordinator) -> None:
        """Ce qui se passe quand une voiture roule sur le bloc."""
        pass


class LigneArrivee(Bloc):
    """Ligne d'arrivee: ajoute un tour si tous les points de passage ont ete franchis."""

    def effet(self, car, coordinator) -> None:
        coordinator.passer_ligne_arrivee(car)


class Boost(Bloc):
    """Bloc de boost: donne un bonus d'acceleration."""

    def effet(self, car, coordinator) -> None:
        car.boost()


class BlocDepart(Bloc):
    """Bloc de depart d'un joueur, indique ou la voiture apparait."""

    def __init__(self, zone: tuple[int, int, int, int], numero_joueur: int):
        super().__init__(zone)
        self.numero_joueur = numero_joueur

    def effet(self, car, coordinator) -> None:
        pass  # rouler sur un bloc de depart ne fait rien
