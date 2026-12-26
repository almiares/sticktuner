"""Exercise both languages with mock hardware; never emit vJoy."""
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from main import Window, Q, STYLE
from i18n import set_language, load_language
from analysis_core import ROLES

def run():
    app=Q.QApplication([])
    app.setQuitOnLastWindowClosed(False)
    app.setStyle("Fusion");app.setStyleSheet(STYLE)
    with TemporaryDirectory() as root:
        for lang,diag,role,move,correction in [
            ("es","Diagnóstico","X (centrado)","Movimiento","Corrección / vJoy"),
            ("en","Diagnostic","X (centered)","Movement","Correction / vJoy"),
        ]:
            set_language(lang)
            w=Window(True,settings_root=root)
            w.show();w.timer.stop();w.ui_timer.stop()
            w.sample();w.refresh();app.processEvents()
            assert w.tabs.tabText(1)==diag
            assert w.tabs.tabText(2)==correction
            card=next(iter(w.cards.values()))
            assert card.roles[0].currentText()==role
            assert card.roles[0].currentData()==ROLES[0]
            card.roles[0].setCurrentIndex(2)
            assert card.state.roles[0]==ROLES[2]
            w.demo_control.setCurrentIndex(1)
            assert w.demo_control.currentText()==move and w.backend.mode=="Movimiento"
            assert w.correction.feeder is None
            target="en" if lang=="es" else "es"
            w.startup_panel.language.setCurrentIndex(w.startup_panel.language.findData(target))
            assert load_language(root)==target
            assert w.tabs.tabText(1)==diag  # language applies only next launch
            w.exiting=True;w.close();app.processEvents()
    set_language("es")
    print("Both UI languages, stable role codes and language persistence verified.")

if __name__=="__main__":run()
