"""Utilidades pequeñas compartidas."""

from __future__ import annotations


def solape(a_ini: float, a_fin: float, b_ini: float, b_fin: float) -> float:
    """Duración (s) de la intersección de dos intervalos; 0 si no se tocan."""
    return max(0.0, min(a_fin, b_fin) - max(a_ini, b_ini))
