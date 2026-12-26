"""Capa opcional Windows x64. Usa el DLL instalado por el usuario, no drivers internos."""
from i18n import tr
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
            raise VJoyError(tr("La salida requiere Windows x64 y Python/EXE de 64 bits."))
        p=Path(path).resolve(strict=True)
        if p.name.lower()!="vjoyinterface.dll":
            raise VJoyError(tr("Selecciona vJoyInterface.dll x64 del driver instalado."))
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
            raise VJoyError(tr('No se pudo cargar SDK x64: {0}', e)) from e
        if not self.vJoyEnabled():
            raise VJoyError(tr("vJoy no está habilitado en Windows."))
        dll,driver=C.c_uint16(),C.c_uint16()
        if not self.DriverMatch(C.byref(dll),C.byref(driver)):
            raise VJoyError(tr('SDK y driver no coinciden ({0:#x} / {1:#x}).', dll.value, driver.value))

    def describe(self,device):
        if self.GetVJDStatus(device)!=FREE:
            raise VJoyError(tr('Dispositivo vJoy {0} no disponible: habilítalo y cierra otros feeders.', device))
        ranges={}
        for usage in USAGES:
            lo,hi=LONG(),LONG()
            if not self.GetVJDAxisExist(device,usage) or not self.GetVJDAxisMin(device,usage,C.byref(lo)) or not self.GetVJDAxisMax(device,usage,C.byref(hi)) or hi.value<=lo.value:
                raise VJoyError(tr('vJoy {0}: activa X, Y, Rz y Slider en Configure vJoy.', device))
            ranges[usage]=(lo.value,hi.value)
        if self.GetVJDButtonNumber(device)<16 or self.GetVJDContPovNumber(device)<1:
            raise VJoyError(tr('vJoy {0}: configura 16 botones y 1 POV continuo.', device))
        return ranges

class Feeder:
    """Posee únicamente los dispositivos que adquirió; nunca resetea otros IDs."""
    def __init__(self,api):
        self.api=api
        self.owned={}
        self.last={}

    def start(self,ids=(1,2)):
        if self.owned: raise VJoyError(tr("Salida ya activa."))
        if len(ids)!=2 or len(set(ids))!=2 or any(type(i) is not int or not 1<=i<=16 for i in ids):
            raise VJoyError(tr("Selecciona dos IDs vJoy distintos."))
        configured={i:self.api.describe(i) for i in ids}
        try:
            for i,ranges in configured.items():
                if not self.api.AcquireVJD(i):
                    raise VJoyError(tr('No se pudo adquirir vJoy {0}.', i))
                self.owned[i]=ranges
                if not self.api.ResetVJD(i) or not self.api.ResetButtons(i) or not self.api.ResetPovs(i):
                    raise VJoyError(tr('No se pudo reiniciar vJoy {0}.', i))
                self.send(i,(0.,)*4,(),(0,0))
        except Exception:
            self.stop()
            raise

    def send(self,i,axes,buttons,hat):
        if i not in self.owned or self.api.GetVJDStatus(i)!=OWN:
            raise VJoyError(tr('Se perdió el control de vJoy {0}.', i))
        if len(axes)!=4: raise VJoyError(tr("Cantidad de ejes inválida."))
        ranges=self.owned[i]
        last_axes,last_buttons,last_hat=self.last.get(i,({},set(),None))
        current={}
        for usage,value in zip(USAGES,axes):
            low,high=ranges[usage];digital=round(low+(clamp(value)+1)*(high-low)/2)
            current[usage]=digital
            if last_axes.get(usage)!=digital and not self.api.SetAxis(digital,i,usage):
                raise VJoyError(tr('No se pudo escribir eje vJoy {0}.', i))
        pressed={b for b in buttons if 1<=b<=16}
        for b in last_buttons^pressed:
            if not self.api.SetBtn(int(b in pressed),i,b):
                raise VJoyError(tr('No se pudo escribir botón vJoy {0}.', i))
        angle=hat_angle(hat)
        if angle!=last_hat and not self.api.SetContPov(angle,i,1):
            raise VJoyError(tr('No se pudo escribir POV vJoy {0}.', i))
        self.last[i]=(current,pressed,angle)

    def stop(self):
        warnings=[]
        for i in list(self.owned):
            try:
                if self.api.GetVJDStatus(i)==OWN:
                    # Reset libera botones/POV; fuerza punto medio de los cuatro ejes.
                    if not self.api.ResetVJD(i): warnings.append(tr('vJoy {0}: falló reset', i))
                    if not self.api.ResetButtons(i): warnings.append(tr('vJoy {0}: falló liberar botones', i))
                    if not self.api.ResetPovs(i): warnings.append(tr('vJoy {0}: falló liberar POV', i))
                    for usage,(low,high) in self.owned[i].items():
                        if not self.api.SetAxis(round((low+high)/2),i,usage):
                            warnings.append(tr('vJoy {0}: falló neutralización', i))
                    if not self.api.SetContPov(0xffffffff,i,1): warnings.append(tr('vJoy {0}: falló POV', i))
                else:
                    warnings.append(tr('vJoy {0}: posesión perdida', i))
            except Exception as e:
                warnings.append(f"vJoy {i}: {e}")
            finally:
                try: self.api.RelinquishVJD(i)
                except Exception as e: warnings.append(f"vJoy {i}: {e}")
        self.owned.clear();self.last.clear()
        return warnings
