# Kart-Engine v2.3
import threading
import numpy as np
import sounddevice as sd


class _EngineMixer:
    def __init__(self, sample_rate: int = 44100, blocksize: int = 512) -> None:
        self.sample_rate = sample_rate
        self.blocksize = blocksize
        self._lock = threading.Lock()
        self._engines: list["EngineSynth"] = []
        self._stream: sd.OutputStream | None = None

    def register(self, engine: "EngineSynth") -> None:
        with self._lock:
            if engine not in self._engines:
                self._engines.append(engine)
        self._ensure_stream_started()

    def unregister(self, engine: "EngineSynth") -> None:
        with self._lock:
            if engine in self._engines:
                self._engines.remove(engine)
            should_stop = len(self._engines) == 0
        if should_stop:
            self._stop_stream_if_idle()

    def _audio_callback(self, outdata, frames, time_info, status) -> None:
        if status:
            pass

        with self._lock:
            engines = list(self._engines)

        if not engines:
            outdata.fill(0.0)
            return

        mix = np.zeros(frames, dtype=np.float32)
        for engine in engines:
            mix += engine.render_block(frames)

        mix /= float(len(engines))
        outdata[:, 0] = np.tanh(mix).astype(np.float32)

    def _ensure_stream_started(self) -> None:
        if self._stream is not None and self._stream.active:
            return
        self._stream = sd.OutputStream(
            samplerate=self.sample_rate,
            channels=1,
            dtype="float32",
            blocksize=self.blocksize,
            callback=self._audio_callback,
        )
        self._stream.start()

    def _stop_stream_if_idle(self) -> None:
        if self._stream is not None:
            self._stream.stop()
            self._stream.close()
            self._stream = None


class EngineSynth:
    _shared_mixers: dict[int, _EngineMixer] = {}

    def __init__(self, sample_rate: int = 44100, cylinders: int = 4):
        self.sample_rate = sample_rate
        self.cylinders = cylinders
        self.rpm = 0
        self.throttle = 0  # 0.0 (relâché) à 1.0 (plein gaz)
        self.phases = np.zeros(6, dtype=np.float64)
        self.lp_state = 0.0
        self._running = False

        if sample_rate not in EngineSynth._shared_mixers:
            EngineSynth._shared_mixers[sample_rate] = _EngineMixer(sample_rate=sample_rate)
        self._mixer = EngineSynth._shared_mixers[sample_rate]

    def set_state(self, rpm: float, throttle: float) -> None:
        if self.rpm > 4800.0:
            rpm = 4600.0  # simule le rupteur du moteur
        self.rpm = max(600.0, min(5000.0, float(rpm)))
        self.throttle = max(0.0, min(1.0, float(throttle)))

    def _fundamental_freq(self) -> float:
        # Moteur 4 temps : N/2 impulsions par tour de vilebrequin
        rps = self.rpm / 60.0
        return rps * (self.cylinders / 2.0)

    def render_block(self, num_frames: int) -> np.ndarray:
        f0 = self._fundamental_freq()
        t_step = np.arange(num_frames, dtype=np.float64) / self.sample_rate

        # Pondération des 6 premières harmoniques selon le régime et la charge
        harmonics = np.arange(1, 7, dtype=np.float64)
        base_weights = np.array([1.0, 0.65, 0.35, 0.22, 0.12, 0.07])
        high_harm_boost = 1.0 + 1.8 * self.throttle * (harmonics / 6.0)
        weights = base_weights * high_harm_boost

        signal = np.zeros(num_frames, dtype=np.float64)

        for idx, (h, w) in enumerate(zip(harmonics, weights)):
            freq = f0 * h
            # Évite le repliement spectral (aliasing) en respectant la condition de Nyquist
            if freq >= self.sample_rate * 0.45:
                continue
            phase_inc = 2.0 * np.pi * freq / self.sample_rate
            phases = self.phases[idx] + phase_inc * np.arange(num_frames, dtype=np.float64)
            # Mélange sinusoïde + légère saturation douce pour plus de grain
            wave = np.sin(phases) + 0.25 * np.sin(2.0 * phases)
            signal += w * wave
            self.phases[idx] = phases[-1] + phase_inc

        # Bruit filtré passe-bas (1er ordre) pour l'échappement et l'admission
        white_noise = np.random.normal(0.0, 1.0, size=num_frames)
        cutoff = 180.0 + 900.0 * self.throttle + 0.12 * self.rpm
        rc = 1.0 / (2.0 * np.pi * cutoff)
        dt = 1.0 / self.sample_rate
        alpha = dt / (rc + dt)

        filtered_noise = np.empty(num_frames, dtype=np.float64)
        y = self.lp_state
        for i in range(num_frames):
            y = y + alpha * (white_noise[i] - y)
            filtered_noise[i] = y
        self.lp_state = y

        noise_gain = 0.5 * (0.05 + 0.1 * self.throttle)
        mix = 0.22 * signal + noise_gain * filtered_noise

        # Limiteur doux (tanh) pour éviter la saturation numérique
        return np.tanh(mix).astype(np.float32)

    def demmarer_moteur(self) -> None:
        if self._running:
            return
        self._running = True
        self._mixer.register(self)

    def stop_moteur(self) -> None:
        if not self._running:
            return
        self._running = False
        self._mixer.unregister(self)
