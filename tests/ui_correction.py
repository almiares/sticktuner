"""Prueba GUI de corrección con datos y SDK simulados; sin salida a hardware."""
import sys
from pathlib import Path
from unittest.mock import patch
from tempfile import TemporaryDirectory
import time
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
sys.path.insert(0,str(Path(__file__).resolve().parent))
from main import Window,STYLE,Q
from test_correction import FakeAPI

def run():
    app=Q.QApplication([]);app.setStyle("Fusion");app.setStyleSheet(STYLE)
    settings=TemporaryDirectory()
    w=Window(True,settings_root=settings.name);w.show();w.timer.stop();w.ui_timer.stop()
    w.sample();w.refresh();app.processEvents()
    panel=w.correction
    assert [s.selected() for s in panel.slots]==list(w.states)
    assert not panel.start_btn.isEnabled()
    keys=list(w.states);right=w.states[keys[1]]
    now=time.monotonic()
    right.history.clear()
    for i in range(50):right.history.append((now-i*.015,"test",(0.,0.,.025,.5)))
    panel.slots[1].capture()
    assert abs(panel.slots[1].config().axes[2].center-.025)<.00001
    panel.slots[1].fields[2][2].setValue(2.)
    panel.slots[1].fields[2][3].setValue(110)
    panel.slots[1].fields[1][5].setChecked(True)
    with TemporaryDirectory() as t:
        p=str(Path(t)/"profile.json")
        with patch.object(Q.QFileDialog,"getSaveFileName",return_value=(p,"JSON")):panel.save_profile()
        panel.slots[1].fields[2][3].setValue(100)
        with patch.object(Q.QFileDialog,"getOpenFileName",return_value=(p,"JSON")):panel.load_profile()
        assert panel.slots[1].config().axes[2].gain==1.1
        assert panel.slots[1].config().axes[1].invert
    fake=FakeAPI()
    with patch.object(panel,"api",return_value=fake):
        panel.activate()
        assert panel.feeder is None and not fake.owned # demo must never emit
    # Synthetic hardware-flag exercise ONLY with fake SDK.
    w.demo=False
    with patch.object(panel,"api",return_value=fake),patch.object(Q.QMessageBox,"question",return_value=Q.QMessageBox.StandardButton.Yes):
        panel.activate()
        assert fake.owned=={1,2} and panel.feeder is not None
        assert not panel.slots[0].device.isEnabled()
        right.connected=False
        panel.feed()
        assert panel.feeder is None and fake.owned==set()
        assert panel.slots[0].device.isEnabled()
    w.close()
    settings.cleanup()
    print("GUI corrección: captura, perfil, demo sin emisión, activación ficticia y parada por desconexión correctas.")

if __name__=="__main__":run()
