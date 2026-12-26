"""Capa opcional Windows x64. Usa el DLL instalado por el usuario, no drivers internos."""
import ctypes as C
from pathlib import Path
import os
from correction_core import USAGES, hat_angle, clamp

UINT=C.c_uint32
LONG=C.c_int32
BOOL=C.c_int32
BYTE=C.c_uint8
DWORD=C.c_uint32
FREE=1
OWN=0

class VJoyError(RuntimeError): pass

def installed_dll():
    if os.name!="nt": return None
    base=Path(os.environ.get("ProgramFiles",r"C:\Program Files"))/"vJoy"
    for suffix in ("x64/vJoyInterface.dll","SDK/lib/amd64/vJoyInterface.dll","vJoyInterface.dll","SDK/lib/x64/vJoyInterface.dll"):
        p=base/suffix
        if p.is_file(): return str(p)
    return None

class VJoyAPI:
    def __init__(self,path):
        if os.name!="nt" or C.sizeof(C.c_void_p)!=8:
            raise VJoyError("La salida requiere Windows x64 y Python/EXE de 64 bits.")
        p=Path(path).resolve(strict=True)
        if p.name.lower()!="vjoyinterface.dll":
            raise VJoyError("Selecciona vJoyInterface.dll x64 del driver instalado.")
        try:
            self.dll=C.CDLL(str(p),winmode=0x1100)
            def bind(name,ret,*args):
                fn=getattr(self.dll,name); fn.argtypes=args;fn.restype=ret;setattr(self,name,fn)
            bind("vJoyEnabled",BOOL)
            bind("DriverMatch",BOOL,C.POINTER(C.c_uint16),C.POINTER(C.c_uint16))
            bind("GetVJDStatus",C.c_int,UINT)
            bind("AcquireVJD",BOOL,UINT)
            bind("RelinquishVJD",None,UINT)
            bind("GetVJDAxisExist",BOOL,UINT,UINT)
            bind("GetVJDAxisMin",BOOL,UINT,UINT,C.POINTER(LONG))
            bind("GetVJDAxisMax",BOOL,UINT,UINT,C.POINTER(LONG))
            bind("GetVJDButtonNumber",C.c_int,UINT)
            bind("GetVJDContPovNumber",C.c_int,UINT)
            bind("ResetVJD",BOOL,UINT)
            bind("ResetButtons",BOOL,UINT)
            bind("ResetPovs",BOOL,UINT)
            bind("SetAxis",BOOL,LONG,UINT,UINT)
            bind("SetBtn",BOOL,BOOL,UINT,BYTE)
            bind("SetContPov",BOOL,DWORD,UINT,BYTE)
        except (OSError,AttributeError) as e:
            raise VJoyError(f"No se pudo cargar SDK x64: {e}") from e
        if not self.vJoyEnabled():
            raise VJoyError("vJoy no está habilitado en Windows.")
        dll,driver=C.c_uint16(),C.c_uint16()
        if not self.DriverMatch(C.byref(dll),C.byref(driver)):
            raise VJoyError(f"SDK y driver no coinciden ({dll.value:#x} / {driver.value:#x}).")

    def describe(self,device):
        if self.GetVJDStatus(device)!=FREE:
            raise VJoyError(f"Dispositivo vJoy {device} no disponible: habilítalo y cierra otros feeders.")
        ranges={}
        for usage in USAGES:
            lo,hi=LONG(),LONG()
            if not self.GetVJDAxisExist(device,usage) or not self.GetVJDAxisMin(device,usage,C.byref(lo)) or not self.GetVJDAxisMax(device,usage,C.byref(hi)) or hi.value<=lo.value:
                raise VJoyError(f"vJoy {device}: activa X, Y, Rz y Slider en Configure vJoy.")
            ranges[usage]=(lo.value,hi.value)
        if self.GetVJDButtonNumber(device)<16 or self.GetVJDContPovNumber(device)<1:
            raise VJoyError(f"vJoy {device}: configura 16 botones y 1 POV continuo.")
        return ranges

class Feeder:
    """Posee únicamente los dispositivos que adquirió; nunca resetea otros IDs."""
    def __init__(self,api):
        self.api=api
        self.owned={}
        self.last={}

    def start(self,ids=(1,2)):
        if self.owned: raise VJoyError("Salida ya activa.")
        if len(ids)!=2 or len(set(ids))!=2 or any(type(i) is not int or not 1<=i<=16 for i in ids):
            raise VJoyError("Selecciona dos IDs vJoy distintos.")
        configured={i:self.api.describe(i) for i in ids}
        try:
            for i,ranges in configured.items():
                if not self.api.AcquireVJD(i):
                    raise VJoyError(f"No se pudo adquirir vJoy {i}.")
                self.owned[i]=ranges
                if not self.api.ResetVJD(i) or not self.api.ResetButtons(i) or not self.api.ResetPovs(i):
                    raise VJoyError(f"No se pudo reiniciar vJoy {i}.")
                self.send(i,(0.,)*4,(),(0,0))
        except Exception:
            self.stop()
            raise

    def send(self,i,axes,buttons,hat):
        if i not in self.owned or self.api.GetVJDStatus(i)!=OWN:
            raise VJoyError(f"Se perdió el control de vJoy {i}.")
        if len(axes)!=4: raise VJoyError("Cantidad de ejes inválida.")
        ranges=self.owned[i]
        last_axes,last_buttons,last_hat=self.last.get(i,({},set(),None))
        current={}
        for usage,value in zip(USAGES,axes):
            low,high=ranges[usage];digital=round(low+(clamp(value)+1)*(high-low)/2)
            current[usage]=digital
            if last_axes.get(usage)!=digital and not self.api.SetAxis(digital,i,usage):
                raise VJoyError(f"No se pudo escribir eje vJoy {i}.")
        pressed={b for b in buttons if 1<=b<=16}
        for b in last_buttons^pressed:
            if not self.api.SetBtn(int(b in pressed),i,b):
                raise VJoyError(f"No se pudo escribir botón vJoy {i}.")
        angle=hat_angle(hat)
        if angle!=last_hat and not self.api.SetContPov(angle,i,1):
            raise VJoyError(f"No se pudo escribir POV vJoy {i}.")
        self.last[i]=(current,pressed,angle)

    def stop(self):
        warnings=[]
        for i in list(self.owned):
            try:
                if self.api.GetVJDStatus(i)==OWN:
                    # Reset libera botones/POV; fuerza punto medio de los cuatro ejes.
                    if not self.api.ResetVJD(i): warnings.append(f"vJoy {i}: falló reset")
                    if not self.api.ResetButtons(i): warnings.append(f"vJoy {i}: falló liberar botones")
                    if not self.api.ResetPovs(i): warnings.append(f"vJoy {i}: falló liberar POV")
                    for usage,(low,high) in self.owned[i].items():
                        if not self.api.SetAxis(round((low+high)/2),i,usage):
                            warnings.append(f"vJoy {i}: falló neutralización")
                    if not self.api.SetContPov(0xffffffff,i,1): warnings.append(f"vJoy {i}: falló POV")
                else:
                    warnings.append(f"vJoy {i}: posesión perdida")
            except Exception as e:
                warnings.append(f"vJoy {i}: {e}")
            finally:
                try: self.api.RelinquishVJD(i)
                except Exception as e: warnings.append(f"vJoy {i}: {e}")
        self.owned.clear();self.last.clear()
        return warnings
