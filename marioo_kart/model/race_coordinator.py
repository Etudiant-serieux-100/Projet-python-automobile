# Kart-Engine v2.3
from model.car import Car
from model.circuit import Circuit


class RaceCoordinator:
    """Gere l'etat de la course: tours, points de passage et vainqueur."""

    def __init__(self, circuit: Circuit, cars: list[Car]):
        self.circuit = circuit
        self.cars = cars
        self.nb_tours = circuit.Nb_de_tours
        self.vainqueur: Car | None = None

        for car in self.cars:
            car.tours = 0
            car.next_checkpoint_index = 0
            car.dernier_checkpoint = (car.x, car.y)  # au debut c'est la position de depart

    def update(self) -> None:
        """Regarde sur quels blocs sont les voitures et applique leur effet."""
        for car in self.cars:
            for bloc in self.circuit.checkpoints + self.circuit.blocs:
                if bloc.contient(car.x, car.y):
                    bloc.effet(car, self)

    def passer_checkpoint(self, car: Car, checkpoint) -> None:
        """Valide le point de passage s'il est bien le prochain de la voiture."""
        index = self.circuit.checkpoints.index(checkpoint)
        if index == car.next_checkpoint_index:
            car.next_checkpoint_index += 1
            car.dernier_checkpoint = (car.x, car.y)

    def passer_ligne_arrivee(self, car: Car) -> None:
        """Ajoute un tour a la voiture si elle a franchi tous les points de passage."""
        if car.next_checkpoint_index < len(self.circuit.checkpoints):
            return  # il manque des checkpoints, le tour ne compte pas

        car.tours += 1
        car.next_checkpoint_index = 0
        car.dernier_checkpoint = (car.x, car.y)
        print(f"Joueur {self.cars.index(car) + 1} : tour {car.tours}/{self.nb_tours}")

        if car.tours >= self.nb_tours and self.vainqueur is None:
            self.vainqueur = car

    def numero_vainqueur(self) -> int:
        """Numero du joueur qui a gagne (1 ou 2), 0 si personne."""
        if self.vainqueur is None:
            return 0
        return self.cars.index(self.vainqueur) + 1
