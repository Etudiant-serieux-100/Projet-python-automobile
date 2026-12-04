from pathlib import Path
import pygame


class MusicPlayer:
    def __init__(
        self,
        stages_dir: str | Path = Path("marioo_kart") / "view" / "graphics" / "Stages",
        volume: float = 0.5,
    ):
        self.stages_dir = Path(stages_dir)
        self.volume = volume
        self._current_track: Path | None = None
        self._enabled = False

        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init()
            pygame.mixer.music.set_volume(self.volume)
            self._enabled = True
        except pygame.error as exc:
            print(f"[Audio musique] Initialisation impossible : {exc}")

    def _trouver_fichier_musique(self, lvl: int) -> Path | None:
        if lvl == 0:
            menu_dir = self.stages_dir / "Menu"
            for ext in (".mp3", ".ogg", ".wav"):
                chemin = menu_dir / f"Menu{ext}"
                if chemin.exists():
                    return chemin
            return None

        stage = lvl // 10
        niveau_dans_stage = lvl % 10
        stage_dir = self.stages_dir / f"Stage{stage}"

        for ext in (".mp3", ".ogg", ".wav"):
            chemin = stage_dir / f"Level{niveau_dans_stage}{ext}"
            if chemin.exists():
                return chemin
        return None

    

    def play_for_level(self, lvl: int, loops: int = -1) -> None:
        if not self._enabled:
            return

        track = self._trouver_fichier_musique(lvl)
        if track is None:
            if lvl == 0:
                print(
                    f"[Audio musique] Fichier introuvable pour le menu "
                    f"({self.stages_dir / 'Menu' / 'Menu.mp3'})."
                )
            else:
                stage = lvl // 10
                niveau_dans_stage = lvl % 10
                print(
                    f"[Audio musique] Fichier introuvable pour lvl={lvl} "
                    f"(Stage{stage}/Level{niveau_dans_stage}.mp3)."
                )
            return

        if track == self._current_track and pygame.mixer.music.get_busy():
            return

        try:
            pygame.mixer.music.load(str(track))
            pygame.mixer.music.set_volume(self.volume)
            pygame.mixer.music.play(loops=loops)
            self._current_track = track
        except pygame.error as exc:
            print(f"[Audio musique] Erreur de lecture ({track}) : {exc}")

    def stop(self) -> None:
        if self._enabled:
            pygame.mixer.music.stop()
            self._current_track = None

    def set_volume(self, volume: float) -> None:
        self.volume = max(0.0, min(1.0, float(volume)))
        if self._enabled:
            pygame.mixer.music.set_volume(self.volume)
