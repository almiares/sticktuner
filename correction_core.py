"""Transformaciones originales y validación de perfiles. No emite entradas."""
from dataclasses import dataclass, asdict, field
from pathlib import Path
from i18n import tr
import json
import math
import os
import tempfile
import numpy as np

NAMES = ("X", "Y", "Giro", "Slider")
USAGES = (0x30, 0x31, 0x35, 0x36)
PROFILE_VERSION = 2
MAX_CENTER = .25

def clamp(v, lo=-1., hi=1.):
    return min(hi, max(lo, v))

def number(v, lo, hi, name):
    if isinstance(v,bool) or not isinstance(v,(int,float)) or not math.isfinite(v) or not lo<=v<=hi:
        raise ValueError(tr('{0}: valor inválido ({1} a {2}).', name, lo, hi))
    return float(v)

@dataclass
class AxisConfig:
    source: int
    center: float = 0.
    deadzone: float = 0.
    gain: float = 1.
    curve: float = 1.
    invert: bool = False

    def validate(self, slider=False):
        if type(self.source) is not int or not 0<=self.source<32:
            raise ValueError(tr("Índice de eje fuera de rango."))
        number(self.center,-MAX_CENTER,MAX_CENTER,tr("Centro"))
        number(self.deadzone,0,.5,"Deadzone")
        number(self.gain,.1,2.,tr("Sensibilidad"))
        number(self.curve,.3,3.,tr("Curva"))
        if type(self.invert) is not bool:
            raise ValueError(tr("Inversión inválida."))
        if slider and (self.center!=0 or self.deadzone!=0):
            raise ValueError(tr("Slider: no admite centrado ni deadzone."))

    def transform(self, raw, slider=False):
        raw=number(raw,-1,1,tr("Entrada"))
        if slider:
            # Deslizante unipolar: posición física inferior a superior, sin centro.
            p=(raw+1)/2
            if self.invert: p=1-p
            return 2*clamp(self.gain*p**self.curve,0,1)-1
        shifted=(raw-self.center)/(1-self.center if raw>=self.center else 1+self.center)
        shifted=clamp(shifted)
        magnitude=max(0.,(abs(shifted)-self.deadzone)/(1-self.deadzone))
        result=math.copysign(clamp(self.gain*magnitude**self.curve,0,1),shifted)
        return -result if self.invert else result

@dataclass
class SlotConfig:
    axes: list = field(default_factory=lambda:[AxisConfig(i) for i in range(4)])
    def validate(self,count=None):
        if len(self.axes)!=4:
            raise ValueError(tr("Se requieren cuatro ejes por joystick."))
        for i,c in enumerate(self.axes): c.validate(i==3)
        ids=[a.source for a in self.axes]
        if len(set(ids))!=4:
            raise ValueError(tr("Asigna cuatro ejes SDL distintos."))
        if count is not None and max(ids)>=count:
            raise ValueError(tr("La asignación contiene ejes no disponibles."))
    def transform(self, raw):
        self.validate(len(raw))
        return tuple(cfg.transform(raw[cfg.source],i==3) for i,cfg in enumerate(self.axes))

def capture_centers(config, samples):
    """Mediana de ventana quieta; rechaza movimientos, centros anómalos y pocos datos."""
    if len(samples)<20:
        raise ValueError(tr("Se requieren al menos 20 muestras recientes. Espera con la palanca suelta."))
    config.validate(len(samples[0]))
    a=np.asarray(samples,dtype=float)
    if a.ndim!=2 or not np.isfinite(a).all():
        raise ValueError(tr("Muestras inválidas."))
    centers=[]
    for cfg in config.axes[:3]:
        x=a[:,cfg.source]
        median=float(np.median(x))
        if np.max(x)-np.min(x)>.02 or abs(median)>MAX_CENTER:
            raise ValueError(tr("Palanca en movimiento o demasiado lejos del centro. Suelta y repite."))
        centers.append(median)
    return centers

def profile_payload(slots):
    if len(slots)!=2: raise ValueError(tr("Se requieren dos perfiles."))
    for slot in slots: slot.validate()
    return {"version":PROFILE_VERSION,"slots":[{"axes":[asdict(c) for c in slot.axes]} for slot in slots]}

def read_profile(path):
    p=Path(path)
    if p.stat().st_size>65536: raise ValueError(tr("Perfil demasiado grande."))
    return parse_profile(json.loads(p.read_text(encoding="utf-8")))

def parse_profile(data):
    if not isinstance(data,dict) or data.get("version")!=PROFILE_VERSION or not isinstance(data.get("slots"),list) or len(data["slots"])!=2:
        raise ValueError(tr("Formato de perfil no compatible."))
    configs=[]
    for slot in data["slots"]:
        if not isinstance(slot,dict) or not isinstance(slot.get("axes"),list) or len(slot["axes"])!=4:
            raise ValueError(tr("Perfil incompleto."))
        axes=[]
        for a in slot["axes"]:
            if not isinstance(a,dict) or set(a)!={"source","center","deadzone","gain","curve","invert"}:
                raise ValueError(tr("Eje de perfil inválido."))
            axes.append(AxisConfig(**a))
        cfg=SlotConfig(axes)
        cfg.validate()
        configs.append(cfg)
    return configs

def save_profile(path,slots):
    p=Path(path)
    payload=json.dumps(profile_payload(slots),ensure_ascii=False,indent=2,allow_nan=False)
    # Escritura atómica, sin tocar perfiles ajenos.
    tmp=None
    try:
        with tempfile.NamedTemporaryFile(mode="w",encoding="utf-8",dir=p.parent,prefix=".sticktuner-",delete=False) as f:
            tmp=f.name
            f.write(payload)
        os.replace(tmp,p)
    finally:
        if tmp and os.path.exists(tmp): os.unlink(tmp)

def is_t16000(name):
    token="".join(c for c in name.lower() if c.isalnum())
    return "t16000" in token and "vjoy" not in token

def hat_angle(hat):
    x,y=hat
    if x==0 and y==0: return 0xffffffff
    return round((math.degrees(math.atan2(x,y))%360)*100)
