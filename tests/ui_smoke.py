"""Prueba funcional sin hardware; ejecuta desde la raíz del proyecto."""
import csv
import os
import sys
import tempfile
import time
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from main import Window, STYLE, Q, QtCore, Diagnostic
from analysis_core import phase_at

def run():
    app=Q.QApplication([])
    app.setStyle("Fusion")
    app.setStyleSheet(STYLE)
    w=Window(True)
    w.show()
    w.timer.stop()
    w.ui_timer.stop()
    w.sample()
    w.refresh()
    app.processEvents()
    assert len(w.states)==2 and len(w.cards)==2 and len(w.curves)==4
    keys=list(w.states)
    d=Diagnostic(0,{k:s.roles for k,s in w.states.items()})
    for i in range(2150):
        t=i/50
        phase,_,record,_=phase_at(t)
        v=(-1 if i%2 else 1) if phase=="travel" else (0 if record else .8)
        d.feed(t,{keys[0]:(v,v,v,.5),keys[1]:(v,v,v if phase=="travel" else .025,-.5)})
    w.diagnostic=d
    w.finish_diag()
    assert w.result_table.rowCount()==8
    assert w.results[keys[1]][2].deadzone_pct==3.0
    assert w.results[keys[0]][3].deadzone_pct is None
    w.apply_zones()
    assert w.states[keys[1]].zones[2]==3.0
    with tempfile.TemporaryDirectory() as temp:
        hist=str(Path(temp)/"history.csv")
        diag=str(Path(temp)/"diagnostic.csv")
        with patch.object(Q.QFileDialog,"getSaveFileName",return_value=(hist,"CSV")):
            w.export_history()
        with patch.object(Q.QFileDialog,"getSaveFileName",return_value=(diag,"CSV")):
            w.export_results()
        for p in [hist,diag]:
            with open(p,encoding="utf-8-sig",newline="") as f:
                rows=list(csv.reader(f))
                assert len(rows)==9, (p,len(rows))
                assert all(r[1]=="simulado" for r in rows[1:])
    w.close()
    print("GUI: dos dispositivos, historial, diagnóstico, DZ visual y ambos CSV correctos.")

if __name__=="__main__": run()
