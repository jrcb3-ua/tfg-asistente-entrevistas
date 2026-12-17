"""Fusión temporal (versión inicial): asigna a cada evento confirmado del ASR el hablante con más solape.

Versión mínima para la arquitectura y el banco de evaluación; la tarjeta 2.3 la refinará.
La PoC 0.3 mostró que asignar palabra a palabra fragmenta los cambios de turno, por eso aquí
se asigna por evento completo, con una tolerancia temporal para absorber el desfase entre ASR
y diarización.
"""

from __future__ import annotations

from .._compat import solape
from ..nucleo.modelos import EventoASR, Rol, Segmento, TurnoHablante


class Fusionador:
    def __init__(self, tolerancia_s: float = 0.3, espera_max_s: float = 3.0):
        self._turnos: list[TurnoHablante] = []
        self._pendientes: list[EventoASR] = []
        self._tolerancia = tolerancia_s
        self._espera_max = espera_max_s
        self._t_diarizado = 0.0

    def anadir_turnos(self, turnos: list[TurnoHablante]) -> None:
        self._turnos.extend(turnos)
        if turnos:
            self._t_diarizado = max(self._t_diarizado, *(t.fin for t in turnos))

    def anadir_evento(self, evento: EventoASR) -> None:
        if evento.confirmado:
            self._pendientes.append(evento)

    def listos(self, t_audio: float, forzar: bool = False) -> list[Segmento]:
        """Devuelve los segmentos cuya diarización ya está disponible (o que esperaron demasiado)."""
        salida, quedan = [], []
        for ev in self._pendientes:
            if forzar or ev.fin <= self._t_diarizado or t_audio - ev.fin >= self._espera_max:
                salida.append(self._asignar(ev))
            else:
                quedan.append(ev)
        self._pendientes = quedan
        return salida

    def _asignar(self, ev: EventoASR) -> Segmento:
        mejor, mejor_solape = None, 0.0
        for t in self._turnos:
            s = solape(ev.inicio - self._tolerancia, ev.fin + self._tolerancia, t.inicio, t.fin)
            if s > mejor_solape:
                mejor, mejor_solape = t, s
        hablante = mejor.hablante if mejor else "desconocido"
        rol = mejor.rol if mejor else Rol.DESCONOCIDO
        return Segmento(ev.texto, ev.inicio, ev.fin, hablante, rol, ev.confianza, True)
