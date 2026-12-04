# Projet-python-automobile
Projet de python rendre le 4 Dec superbement exécuté. Il s'agit d'un jeu de voiture en 2d 2 joueurs comprenant le dérapage et le comportement de la voiture réagis au différents terrains. Les voitures peuvent aussi avoir des boost de vitesse.

Dans le second commit: "ontrol voiture+drift commit"
On été ajoutés les contrôles de la voiture 1 avec les flèches, ainsi que les mécaniques de drift

Dans le commit suivant: "Drift adaptatif au terrain"
La mécanique du drift a été complètement changée pour être plus réaliste, de plus, la physique de la voiture s'adapte deshormès au terrain sur lequel elle évolue.

Aucune ia n'a été utilisée pour ces etapes, seulement l'aide de visual studio code qui fini les lignes avec TAB.

## Prérequis

- Python 3 (testé avec Python 3.14)
- pip
- une sortie son (le bruit du moteur utilise sounddevice)

## Installation

1. Cloner le dépôt
    ```sh
    git clone https://github.com/Etudiant-serieux-100/Projet-python-automobile.git
    cd Projet-python-automobile
    ```

2. Créer un environnement virtuel et l'activer
    ```sh
    python -m venv .venv
    .venv\Scripts\activate
    ```

3. Installer les dépendances
    ```sh
    pip install -r requirements.txt
    ```

On utilise pygame-ce car pygame n'a pas encore de version pour Python 3.14. Le code s'écrit pareil (`import pygame`). Si vous avez déja pygame installé il faut le désinstaller avant (`pip uninstall pygame`).

## Lancer le jeu

Depuis la racine du dépôt (important, les chemins des circuits sont relatifs à ce dossier):

```sh
python marioo_kart/main.py
```

Au lancement d'une course il y a un écran "CHARGEMENT..." de quelques secondes, le temps de construire les textures du circuit.

## Commandes

| Action | Joueur 1 | Joueur 2 |
|---|---|---|
| Accélérer | Z ou W | flèche haut |
| Freiner / reculer | S | flèche bas |
| Tourner à gauche | Q ou A | flèche gauche |
| Tourner à droite | D | flèche droite |

Menus: Entrée pour valider, Echap pour revenir. Dans le choix des véhicules, J1 change avec Q/D et J2 avec les flèches.
En course: Echap met en pause (Entrée pour reprendre, Echap pour revenir au menu).

## Le jeu

- Menu principal, choix du circuit (4 circuits), choix du véhicule pour chaque joueur (4 modèles avec une accélération et une maniabilité différentes).
- Terrains: bitume, terre, glace, herbe, vide (retour au dernier point de passage avec une vitesse nulle), mur (la voiture rebondit).
- Blocs: points de passage (à passer dans l'ordre), ligne d'arrivée (damier), boosts (B orange), blocs de départ (1 et 2).
- La course se fait en 3 tours, le premier joueur qui finit gagne. Un écran de fin affiche le vainqueur.
- Le circuit "Grand Prix glacé" est dessiné à la main (`model/Grids/Dessins`) puis converti en grille avec `model/Image_vers_matrice.py`. Les 3 autres sont générés dans `model/circuit.py`.

## Organisation du code

Le code suit l'architecture MVC du code de départ:

- `model/`: la physique de la voiture (`car.py`), le circuit (`circuit.py`), les terrains (`terrain.py`), les blocs (`bloc.py`, `check_point.py`), l'état de la course (`race_coordinator.py`), le son du moteur (`moteur.py`).
- `view/`: l'affichage avec pygame (`game_view.py`) et les textures.
- `controller/`: la boucle de jeu et les touches.

Le diagramme de classes est dans [docs/diagramme_classes.md](docs/diagramme_classes.md).

## Répartition du travail

- William: physique de la voiture et du drift, terrains, murs, son du moteur, checkpoints, conversion des dessins en circuits, textures.
- Maria: menus de choix du circuit et du véhicule, sprites des véhicules, circuits générés.
- Victor: réparation du merge, classes Terrain / Bloc / RaceCoordinator, ligne d'arrivée, boosts, blocs de départ, vide, menus pause et fin de course, choix du véhicule pour 2 joueurs, README et diagramme de classes.

## Utilisation de l'IA

Victor: (à compléter)

William: (à compléter)

Maria: (à compléter)

## Contributeurs

- William Sanvee
- Maria B.
- Victor Su
