# Kart-Engine v2.3
from pathlib import Path
import numpy as np
from PIL import Image


# Palette de référence : associe chaque code (0 à 5) à une couleur RGB (0 à 255).
# Adaptez ces valeurs RGB aux couleurs exactes de votre dessin.
PALETTE_RGB = {
    0: (40, 40, 40),      #  Bitume
    1: (160, 110, 60),    #  Terre
    2: (180, 225, 255),   #  Glace
    3: (50, 160, 60),     #  Herbe
    4: (20, 20, 20),      #  Vide
    5: (220, 50, 50),     #  Mur
}


def image_vers_matrice(
    chemin_image: str | Path,
    palette_rgb: dict[int, tuple[int, int, int]] = PALETTE_RGB,
) -> np.ndarray:
    """
    Convertit une image en matrice 2D (hauteur, largeur) d'entiers (0 à 5)
    en associant chaque pixel à la couleur la plus proche dans la palette.
    """
    with Image.open(chemin_image) as img:
        img_rgb = img.convert("RGB")
        pixels = np.asarray(img_rgb, dtype=np.float32)  # Forme (H, W, 3)

    codes = sorted(palette_rgb.keys())
    couleurs_ref = np.array(
        [palette_rgb[c] for c in codes], dtype=np.float32
    )  # Forme (K, 3)

    # Distance au carré entre chaque pixel (H, W, 1, 3) et chaque couleur (1, 1, K, 3)
    diff = pixels[:, :, np.newaxis, :] - couleurs_ref[np.newaxis, np.newaxis, :, :]
    dist_sq = np.sum(diff ** 2, axis=-1)  # Forme (H, W, K)

    indices_palette = np.argmin(dist_sq, axis=-1)
    codes_arr = np.array(codes, dtype=np.int64)
    matrice = codes_arr[indices_palette]
    return matrice


def sauvegarder_matrice(matrice: np.ndarray, chemin_sortie: str | Path) -> None:
    """
    Sauvegarde la matrice dans un fichier :
    - .npy : format binaire NumPy (recommandé pour np.load)
    - .csv ou .txt : format texte lisible
    """
    sortie = Path(chemin_sortie)
    sortie.parent.mkdir(parents=True, exist_ok=True)

    if sortie.suffix.lower() == ".npy":
        np.save(sortie, matrice)
    elif sortie.suffix.lower() == ".csv":
        np.savetxt(sortie, matrice, fmt="%d", delimiter=",")
    else:
        np.savetxt(sortie, matrice, fmt="%d")


if __name__ == "__main__":  
        i = 6
        for j in range(8):

            base_dir_dessin = base_dir_dessin = Path("marioo_kart") / "model" / "Grids" / "Dessins"
            base_dir_sortie = Path("marioo_kart") / "model" / "Grids" / "Stage3"

            chemin_dessin = Path(base_dir_dessin) / f"Checkpoint{i}{j+1}.png"
            fichier_sortie = Path(base_dir_sortie) / f"Checkpoint{2}{j+1}.npy"

            matrice_resultante = image_vers_matrice(chemin_dessin, PALETTE_RGB)
            sauvegarder_matrice(matrice_resultante, fichier_sortie)

            print("Matrice générée :", matrice_resultante.shape, matrice_resultante.dtype)
            print("Valeurs présentes :", np.unique(matrice_resultante))
