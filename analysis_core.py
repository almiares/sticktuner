"""Cálculos independientes de Qt/SDL. Valores normalizados por SDL en [-1, 1]."""
from dataclasses import dataclass
import math
import numpy as np

MARGIN_PCT = 0.5
MIN_SAMPLES = 20
ROLES = ("X (centrado)", "Y (centrado)", "Giro (centrado)", "Deslizante (sin centro)", "Otro (centrado)", "Ignorar")
DEFAULT_ROLES = (*ROLES[:4],)

def default_roles(count):
    return [DEFAULT_ROLES[i] if i < len(DEFAULT_ROLES) else "Ignorar" for i in range(count)]

def is_centered(role):
    return role.endswith("(centrado)")

@dataclass(frozen=True)
class AxisResult:
    center_pct: float | None
    jitter_pct: float | None
    return_error_pct: float | None
    max_abs_pct: float | None
    deadzone_pct: float | None
    low_pct: float | None
    high_pct: float | None
    status: str

def calculate_axis(rest, travel, returns, centered=True):
    """Jitter = P95-P05 en reposo; retorno = peor mediana de los tres ciclos.
    Deadzone conservadora: máximo absoluto observado + margen, redondeado hacia arriba.
    No se extrapola ni se corrige ningún valor del dispositivo.
    """
    def clean(sequence):
        arr = np.asarray(sequence, dtype=float).reshape(-1)
        return arr[np.isfinite(arr)] * 100
    rest, travel = clean(rest), clean(travel)
    cycles = [clean(c) for c in returns]
    low = float(np.min(travel)) if len(travel) else None
    high = float(np.max(travel)) if len(travel) else None
    if not centered:
        return AxisResult(None, None, None, None, None, low, high, "Sin centro / excluido")
    if len(rest) < MIN_SAMPLES or len(cycles) != 3 or any(len(c) < MIN_SAMPLES for c in cycles):
        return AxisResult(None, None, None, None, None, low, high, "Datos insuficientes")
    offset = float(np.median(rest))
    jitter = float(np.percentile(rest, 95) - np.percentile(rest, 5))
    returned = float(max(abs(np.median(c)) for c in cycles))
    peak = float(max(np.max(np.abs(rest)), *(np.max(np.abs(c)) for c in cycles)))
    dz = min(100., math.ceil((peak + MARGIN_PCT) * 10 - 1e-9) / 10)
    flags = []
    if abs(offset) >= 0.5:
        flags.append("Deriva")
    if jitter >= 0.5:
        flags.append("Jitter")
    if returned >= 1.0:
        flags.append("Retorno")
    if dz >= 10:
        flags.append("Revisar prueba")
    if low is None or high is None or low > -90 or high < 90:
        flags.append("Recorrido incompleto")
    return AxisResult(offset, jitter, returned, peak, dz, low, high, " · ".join(flags) or "Estable en prueba")

def phase_at(elapsed):
    """10 s reposo, 15 s recorrido, 3 ciclos de 6 s (4 s mover/soltar, 2 s quieto)."""
    if elapsed < 10:
        return "rest", 0, True, 10 - elapsed
    if elapsed < 25:
        return "travel", 0, True, 25 - elapsed
    if elapsed < 43:
        i = int((elapsed - 25) // 6)
        inner = (elapsed - 25) % 6
        return "return", i, inner >= 4, 6 - inner
    return "done", 0, False, 0

class Diagnostic:
    def __init__(self, started, devices):
        self.started = started
        self.roles = {key: tuple(roles) for key, roles in devices.items()}
        self.samples = {key: {"rest": [], "travel": [], "return": [[], [], []]} for key in devices}

    def feed(self, now, values):
        phase, i, recording, _ = phase_at(now - self.started)
        if not recording:
            return
        for key, axis_values in values.items():
            if key not in self.samples or len(axis_values) != len(self.roles[key]):
                continue
            dest = self.samples[key][phase]
            if phase == "return":
                dest = dest[i]
            dest.append(tuple(axis_values))

    def finish(self):
        output = {}
        for key, roles in self.roles.items():
            data = self.samples[key]
            rows = []
            def column(seq, axis):
                return [sample[axis] for sample in seq]
            for axis, role in enumerate(roles):
                rows.append(calculate_axis(column(data["rest"], axis), column(data["travel"], axis),
                                           [column(c, axis) for c in data["return"]], is_centered(role)))
            output[key] = rows
        return output
