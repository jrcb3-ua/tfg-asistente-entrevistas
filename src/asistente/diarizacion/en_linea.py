"""Diarización en línea por ventanas deslizantes con *embeddings* de hablante (tarjeta 1.2).

Esquema común a los dos candidatos propios:

1. Cada `paso_s` se toma la ventana de los últimos `ventana_s` segundos.
2. Un detector de voz (Silero VAD) indica qué parte del último paso es voz.
3. Si hay voz suficiente, se extrae el *embedding* de la ventana (WeSpeaker ResNet34,
   el mismo extractor que usa pyannote community-1) y se etiqueta con la estrategia de la
   subclase:
   - `DiarizadorHuella`: verificación contra la huella del entrevistador registrada al
     inicio (RF de registro de huella). Dos clases fijas: entrevistador / entrevistado.
   - `DiarizadorAgrupamiento`: agrupamiento incremental sin registro previo (idea de diart,
     Coria et al., 2021, reimplementada con modelos actuales); el rol se decide con la
     regla causal «el que menos habla es el entrevistador» (la misma que en la pre-anotación).
4. La etiqueta de un paso se suaviza con voto mayoritario entre el paso anterior, el actual y
   `adelanto` pasos posteriores; por eso un turno sale ≈ `adelanto × paso_s` después.

Los turnos emitidos son definitivos (no se corrigen después).
"""

from __future__ import annotations

from collections import Counter, deque
from collections.abc import Callable

import numpy as np

from ..nucleo.modelos import FRECUENCIA_MUESTREO, BloqueAudio, Rol, TurnoHablante

Extractor = Callable[[np.ndarray], np.ndarray]  # audio -> embedding (cualquier norma)
DetectorVoz = Callable[[np.ndarray], list[tuple[float, float]]]


def _norm(v: np.ndarray) -> np.ndarray:
    v = np.asarray(v, dtype=np.float32).reshape(-1)
    n = float(np.linalg.norm(v))
    return v / n if n > 0 else v


class _DiarizadorVentanas:
    nombre = "en-linea"

    def __init__(
        self,
        extractor: Extractor,
        detector: DetectorVoz,
        paso_s: float = 0.5,
        ventana_s: float = 1.5,
        adelanto: int = 1,
        min_voz: float = 0.3,
    ):
        self._emb, self._vad = extractor, detector
        self._paso, self._ventana, self._adelanto, self._min_voz = paso_s, ventana_s, adelanto, min_voz
        self._n_ventana = int(ventana_s * FRECUENCIA_MUESTREO)
        self._bufer = np.zeros(0, dtype=np.float32)
        self._fin_bufer = 0.0
        self._pendiente_s = 0.0
        # pasos aún no emitidos: (tramos de voz absolutos dentro del paso, etiqueta o None)
        self._pasos: deque = deque()
        self._anterior: str | None = None

    # --- Estrategia (subclases) ---
    def _etiquetar(self, emb: np.ndarray) -> str:
        raise NotImplementedError

    def _rol(self, etiqueta: str, duracion: float) -> Rol:
        raise NotImplementedError

    # --- Puerto Diarizador ---
    def registrar_huella(self, audio: np.ndarray) -> None:  # por defecto no hace nada
        return None

    def procesar(self, bloque: BloqueAudio) -> list[TurnoHablante]:
        self._bufer = np.concatenate([self._bufer, bloque.muestras.astype(np.float32)])[-self._n_ventana :]
        self._fin_bufer = bloque.fin
        self._pendiente_s += bloque.duracion
        if self._pendiente_s + 1e-9 < self._paso:
            return []
        paso = self._pendiente_s
        self._pendiente_s = 0.0
        self._pasos.append(self._analizar(paso))
        return self._emitir(final=False)

    def finalizar(self) -> list[TurnoHablante]:
        if self._pendiente_s > 0.05:
            self._pasos.append(self._analizar(self._pendiente_s))
        return self._emitir(final=True)

    # --- Lógica común ---
    def _analizar(self, paso: float):
        dur = len(self._bufer) / FRECUENCIA_MUESTREO
        ini_bufer = self._fin_bufer - dur
        t0 = self._fin_bufer - paso
        tramos = []
        for ra, rb in self._vad(self._bufer):
            a, b = max(ra + ini_bufer, t0), min(rb + ini_bufer, self._fin_bufer)
            if b - a > 0.05:
                tramos.append((a, b))
        voz = sum(b - a for a, b in tramos)
        if voz < self._min_voz * paso:
            return [], None
        return tramos, self._etiquetar(_norm(self._emb(self._bufer)))

    def _emitir(self, final: bool) -> list[TurnoHablante]:
        salida = []
        while len(self._pasos) > (0 if final else self._adelanto):
            tramos, etiqueta = self._pasos.popleft()
            if etiqueta is not None:
                vecinos = [self._anterior, etiqueta] + [e for _, e in list(self._pasos)[: self._adelanto]]
                votos = Counter(e for e in vecinos if e is not None)
                mejor = max(votos.values())
                # Empate: se mantiene la etiqueta propia del paso.
                elegida = etiqueta if votos[etiqueta] == mejor else votos.most_common(1)[0][0]
                for a, b in tramos:
                    salida.append(TurnoHablante(elegida, a, b, self._rol(elegida, b - a)))
                self._anterior = elegida
        return salida


class DiarizadorHuella(_DiarizadorVentanas):
    """Verificación del entrevistador contra su huella de voz registrada al inicio."""

    nombre = "huella"
    necesita_huella = True

    def __init__(self, extractor, detector, umbral: float = 0.4, **kw):
        super().__init__(extractor, detector, **kw)
        self._umbral = umbral
        self._huella: np.ndarray | None = None
        self._otro_suma: np.ndarray | None = None

    def registrar_huella(self, audio: np.ndarray) -> None:
        n, salto = self._n_ventana, self._n_ventana // 2
        trozos = [audio[i : i + n] for i in range(0, max(1, len(audio) - n + 1), salto)]
        self._huella = _norm(np.mean([_norm(self._emb(t)) for t in trozos if len(t) >= n // 2], axis=0))

    def _etiquetar(self, emb: np.ndarray) -> str:
        if self._huella is None:
            raise RuntimeError("DiarizadorHuella necesita registrar_huella() antes de procesar audio")
        s_e = float(emb @ self._huella)
        if self._otro_suma is None:
            es_entrevistador = s_e >= self._umbral
        else:
            # Con un modelo del «otro» ya formado, se decide por el más parecido (umbral adaptativo).
            es_entrevistador = s_e >= float(emb @ _norm(self._otro_suma))
        if not es_entrevistador and s_e < self._umbral:
            self._otro_suma = emb.copy() if self._otro_suma is None else self._otro_suma + emb
        return "entrevistador" if es_entrevistador else "entrevistado"

    def _rol(self, etiqueta: str, duracion: float) -> Rol:
        return Rol.ENTREVISTADOR if etiqueta == "entrevistador" else Rol.ENTREVISTADO


class DiarizadorAgrupamiento(_DiarizadorVentanas):
    """Agrupamiento incremental de *embeddings* sin registro previo."""

    nombre = "agrupamiento"

    def __init__(self, extractor, detector, umbral_nuevo: float = 0.3, max_hablantes: int = 3, **kw):
        super().__init__(extractor, detector, **kw)
        self._umbral_nuevo, self._max = umbral_nuevo, max_hablantes
        self._centroides: list[np.ndarray] = []  # sumas sin normalizar
        self._tiempo: Counter = Counter()

    def _etiquetar(self, emb: np.ndarray) -> str:
        if not self._centroides:
            self._centroides.append(emb.copy())
            return "H1"
        sims = [float(emb @ _norm(c)) for c in self._centroides]
        k = int(np.argmax(sims))
        if sims[k] < self._umbral_nuevo and len(self._centroides) < self._max:
            self._centroides.append(emb.copy())
            return f"H{len(self._centroides)}"
        self._centroides[k] = self._centroides[k] + emb
        return f"H{k + 1}"

    def _rol(self, etiqueta: str, duracion: float) -> Rol:
        self._tiempo[etiqueta] += duracion
        principales = [h for h, _ in self._tiempo.most_common(2)]
        if len(principales) < 2 or etiqueta not in principales:
            return Rol.DESCONOCIDO
        menos = min(principales, key=lambda h: self._tiempo[h])
        return Rol.ENTREVISTADOR if etiqueta == menos else Rol.ENTREVISTADO


class DiarizadorFueraDeLinea:
    """Cota superior: pyannote community-1 sobre la grabación completa al finalizar (no es streaming)."""

    nombre = "pyannote-offline"

    def __init__(self, dispositivo: str | None = None):
        self._disp = dispositivo
        self._audio: list[np.ndarray] = []

    def registrar_huella(self, audio: np.ndarray) -> None:
        return None

    def procesar(self, bloque: BloqueAudio) -> list[TurnoHablante]:
        self._audio.append(bloque.muestras.astype(np.float32))
        return []

    def finalizar(self) -> list[TurnoHablante]:
        from ..evaluacion.preanotacion import _diarizar

        disp = self._disp or ("cuda" if _hay_cuda() else "cpu")
        turnos, _ = _diarizar(np.concatenate(self._audio), disp)
        tiempo = Counter()
        for h, a, b in turnos:
            tiempo[h] += b - a
        principales = [h for h, _ in tiempo.most_common(2)]
        menos = min(principales, key=lambda h: tiempo[h]) if len(principales) == 2 else None
        return [
            TurnoHablante(h, a, b, Rol.ENTREVISTADOR if h == menos else Rol.ENTREVISTADO)
            for h, a, b in turnos
        ]


def _hay_cuda() -> bool:
    import torch

    return torch.cuda.is_available()


_EXTRACTORES: dict = {}


def extractor_wespeaker(dispositivo: str | None = None) -> Extractor:
    """Extractor de *embeddings* WeSpeaker ResNet34 (vía pyannote.audio) cacheado por proceso."""
    import os

    import torch
    from pyannote.audio import Inference, Model

    disp = dispositivo or ("cuda" if torch.cuda.is_available() else "cpu")
    if disp not in _EXTRACTORES:
        token = os.environ.get("HF_TOKEN")
        modelo = Model.from_pretrained("pyannote/wespeaker-voxceleb-resnet34-LM", token=token)
        inf = Inference(modelo, window="whole")
        inf.to(torch.device(disp))
        _EXTRACTORES[disp] = inf
    inf = _EXTRACTORES[disp]

    def extraer(audio: np.ndarray) -> np.ndarray:
        x = torch.from_numpy(np.ascontiguousarray(audio, dtype=np.float32)).unsqueeze(0)
        return np.asarray(inf({"waveform": x, "sample_rate": FRECUENCIA_MUESTREO})).reshape(-1)

    extraer(np.zeros(FRECUENCIA_MUESTREO, dtype=np.float32))  # calentamiento
    return extraer
