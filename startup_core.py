"""Preferencias locales, último perfil, identificación física conservadora y autorun opt-in."""
from dataclasses import dataclass, asdict
from pathlib import Path
from i18n import tr
import json, os, subprocess, sys, tempfile, re
from correction_core import profile_payload, parse_profile, is_t16000

APP_DIR = "StickTuner"
RUN_KEY = r"Software\Microsoft\Windows\CurrentVersion\Run"
RUN_NAME = "StickTuner"
IDENTITY_RE = re.compile(r"[a-f0-9]{64}\Z")

def config_dir():
    if os.name=="nt":
        return Path(os.environ.get("LOCALAPPDATA") or Path.home()/"AppData"/"Local")/APP_DIR
    return Path(os.environ.get("XDG_CONFIG_HOME") or Path.home()/".config")/"sticktuner"


def atomic_json(path, value):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    tmp=None
    try:
        with tempfile.NamedTemporaryFile("w",encoding="utf-8",dir=path.parent,prefix=".sticktuner-",delete=False) as f:
            tmp=f.name
            json.dump(value,f,ensure_ascii=False,indent=2,allow_nan=False)
        os.replace(tmp,path)
    finally:
        if tmp and os.path.exists(tmp):os.unlink(tmp)

def read_json(path):
    p=Path(path)
    if p.stat().st_size>131072:raise ValueError(tr("Archivo de configuración demasiado grande."))
    return json.loads(p.read_text(encoding="utf-8"))

@dataclass
class Preferences:
    restore: bool=True
    autostart: bool=False
    auto_output: bool=False
    start_hidden: bool=True
    close_to_tray: bool=True

    @classmethod
    def load(cls,path):
        try:d=read_json(path)
        except FileNotFoundError:return cls()
        if not isinstance(d,dict) or d.get("version")!=1:
            raise ValueError(tr("Preferencias no compatibles."))
        defaults=cls()
        for k in asdict(defaults):
            v=d.get(k,getattr(defaults,k))
            if type(v) is not bool:raise ValueError(tr('Preferencia inválida: {0}.', k))
            setattr(defaults,k,v)
        return defaults

    def save(self,path):
        atomic_json(path,{"version":1,**asdict(self)})

@dataclass
class Session:
    configs: list
    identities: list
    dll_path: str | None=None

    def validate(self):
        profile_payload(self.configs)
        if not isinstance(self.identities,list) or len(self.identities)!=2:
            raise ValueError(tr("Se requieren dos identificadores físicos."))
        for identity in self.identities:
            if identity is not None and (not isinstance(identity,str) or not IDENTITY_RE.fullmatch(identity)):
                raise ValueError(tr("Identidad de joystick inválida."))
        if self.dll_path is not None and (not isinstance(self.dll_path,str) or len(self.dll_path)>2048 or not Path(self.dll_path).is_absolute()):
            raise ValueError(tr("Ruta SDK inválida."))

    def save(self,path):
        self.validate()
        atomic_json(path,{"version":1,"profile":profile_payload(self.configs),"identities":self.identities,"dll_path":self.dll_path})

    @classmethod
    def load(cls,path):
        try:d=read_json(path)
        except FileNotFoundError:return None
        if not isinstance(d,dict) or d.get("version")!=1:raise ValueError(tr("Sesión no compatible."))
        s=cls(parse_profile(d.get("profile")),d.get("identities"),d.get("dll_path"))
        s.validate();return s


def resolve_sources(identities,states):
    """Devuelve IDs SDL solo si dos huellas de ruta únicas coinciden sin ambigüedad.
    No usa el orden USB, el GUID del modelo ni el ID temporal para adivinar.
    """
    if len(identities)!=2 or not all(identities) or len(set(identities))!=2:return None
    found=[]
    for identity in identities:
        matches=[k for k,state in states.items() if state.connected and is_t16000(state.snap.name)
                 and state.snap.identity==identity]
        if len(matches)!=1:return None
        found.append(matches[0])
    return tuple(found) if len(set(found))==2 else None

def startup_command():
    """El registro Run ejecuta el programa al iniciar la sesión del usuario, sin elevación."""
    exe=Path(sys.executable).resolve()
    if getattr(sys,"frozen",False):
        args=[str(exe),"--startup"]
    else:
        pythonw=exe.with_name("pythonw.exe")
        args=[str(pythonw if pythonw.is_file() else exe),str(Path(__file__).resolve().parent/"main.py"),"--startup"]
    return subprocess.list2cmdline(args)

def registered_startup():
    if os.name!="nt":return False
    import winreg
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER,RUN_KEY) as key:
            command,_=winreg.QueryValueEx(key,RUN_NAME)
        return command==startup_command()
    except FileNotFoundError:return False

def set_startup(enabled):
    if os.name!="nt":
        if enabled:raise OSError(tr("El inicio automático solo está disponible en Windows."))
        return
    import winreg
    if enabled:
        with winreg.CreateKeyEx(winreg.HKEY_CURRENT_USER,RUN_KEY,0,winreg.KEY_SET_VALUE) as key:
            winreg.SetValueEx(key,RUN_NAME,0,winreg.REG_SZ,startup_command())
    else:
        try:
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER,RUN_KEY,0,winreg.KEY_SET_VALUE) as key:
                winreg.DeleteValue(key,RUN_NAME)
        except FileNotFoundError:pass
