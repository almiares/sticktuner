"""Prueba GUI de recuperación y cierre en bandeja; usa exclusivamente SDK/hardware ficticios."""
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
sys.path.insert(0,str(Path(__file__).resolve().parent))
from main import Window,STYLE,Q
from backend import Snapshot
from correction_ui import CorrectionPanel
from correction_core import SlotConfig
from startup_core import Session,Preferences
from test_correction import FakeAPI

A="a"*64;B="b"*64
class SyntheticBackend:
    def poll(self):
        # Orden nuevo: primero la palanca derecha, segundo la izquierda.
        return [Snapshot(42,"T.16000M","same",(0.,0.,0.,.2),(),((0,0),),B),
                Snapshot(9,"T.16000M","same",(0.,0.,0.,.1),(),((0,0),),A)]
    def close(self):pass

def run():
    app=Q.QApplication([])
    app.setStyle("Fusion");app.setStyleSheet(STYLE)
    with TemporaryDirectory() as td:
        root=Path(td)
        a,b=SlotConfig(),SlotConfig();a.axes[0].deadzone=.1
        Preferences(auto_output=True).save(root/"preferences.json")
        Session([a,b],[A,B]).save(root/"last_session.json")
        api=FakeAPI()
        with patch("main.SDLBackend",side_effect=SyntheticBackend),patch.object(CorrectionPanel,"api",return_value=api):
            w=Window(False,settings_root=root);w.show()
            w.timer.stop();w.ui_timer.stop()
            w.sample();w.refresh()
            assert [s.selected() for s in w.correction.slots]==[9,42]
            assert w.correction.slots[0].config().axes[0].deadzone==.1
            w.startup_panel.auto_at=0
            w.startup_panel.tick()
            assert api.owned=={1,2} and w.correction.feeder is not None
            # Emular la disponibilidad de bandeja para comprobar el evento de cierre.
            w.tray_controller.available=True
            w.close();app.processEvents()
            assert not w.isVisible()
            assert api.owned=={1,2} and not w.shutting_down
            w.show()
            w.exiting=True;w.close();app.processEvents()
            assert not api.owned and w.shutting_down
    print("GUI: perfil recuperado pese a orden invertido, activación ficticia y cierre a tray sin detener; salida completa libera vJoy.")
if __name__=="__main__":run()
