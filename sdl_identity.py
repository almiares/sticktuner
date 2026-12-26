"""Lectura opcional de la ruta del dispositivo desde la misma SDL ya cargada por pygame."""
import ctypes as C
import hashlib
import os

def identity_of(guid,path):
    if not isinstance(path,bytes) or not path:return None
    # La huella identifica ruta y modelo; la ruta real no se almacena.
    return hashlib.sha256(guid.lower().encode("ascii",errors="ignore")+b"\0"+path.lower()).hexdigest()

class SDLIdentity:
    def __init__(self):
        self.path_func=None
        if os.name!="nt":return
        try:
            k=C.WinDLL("kernel32",use_last_error=True)
            k.GetModuleHandleW.argtypes=[C.c_wchar_p];k.GetModuleHandleW.restype=C.c_void_p
            k.GetProcAddress.argtypes=[C.c_void_p,C.c_char_p];k.GetProcAddress.restype=C.c_void_p
            # Pygame en Windows carga SDL2.dll. No abrir una segunda SDL ni DLL externas.
            for name in ("SDL2.dll","SDL2-2.0.dll"):
                handle=k.GetModuleHandleW(name)
                if handle:
                    address=k.GetProcAddress(handle,b"SDL_JoystickPathForIndex")
                    if address:
                        self.path_func=C.CFUNCTYPE(C.c_char_p,C.c_int)(address)
                        break
        except (OSError,AttributeError):
            self.path_func=None

    def get(self,index,guid):
        if not self.path_func:return None
        try:return identity_of(guid,self.path_func(index))
        except (ValueError,OSError,TypeError):return None
