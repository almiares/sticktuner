"""StickTuner | Windows 11 | Solo lectura del hardware."""
from i18n import tr, translated_status, set_language, load_language
import argparse
import csv
from collections import deque
from dataclasses import dataclass, field
from datetime import datetime, timezone
import math
import sys
import time

import numpy as np
from PySide6 import QtCore, QtGui, QtWidgets as Q
import pyqtgraph as pg

from analysis_core import Diagnostic, ROLES, default_roles, is_centered, phase_at
from backend import SDLBackend, DemoBackend
from correction_ui import CorrectionPanel
from startup_ui import StartupPanel,TrayController
from startup_core import config_dir, legacy_config_dir, migrate_legacy

APP = "StickTuner v2.2.0"
COLORS = ["#54dbec", "#a99aff", "#f4bd69", "#61d5a2", "#f18bb7", "#78a8ff"]
MAX_HISTORY = 60
STYLE = """
QWidget { background:#10151d; color:#dbe6f3; font-family:'Segoe UI'; font-size:13px; }
QFrame#panel { background:#171f2a; border:1px solid #303d4e; border-radius:12px; }
QFrame#panel QLabel, QFrame#panel QCheckBox {background:transparent;}
QLabel#title {font-size:25px;font-weight:700;color:#f1f6ff;}
QLabel#subtitle {color:#8fa4bb;font-size:12px;}
QLabel#section {font-size:16px;font-weight:600;color:#f1f6ff;}
QLabel#muted {color:#90a4bb;}
QLabel#status {color:#77e4b1;font-weight:600;}
QPushButton {background:#263547;border:1px solid #40526a;border-radius:7px;padding:8px 13px; font-weight:600;}
QPushButton:hover {background:#354c64;}
QPushButton:pressed {background:#1b2936;}
QPushButton:disabled {background:#1c2530;color:#647489;border-color:#25303c;}
QPushButton#primary {background:#54dbec;color:#062733;border:1px solid #54dbec;}
QPushButton#primary:hover {background:#85f1ff;}
QPushButton#primary:disabled {background:#1c2530;color:#647489;border:1px solid #25303c;}
QCheckBox::indicator {width:14px;height:14px;border:1px solid #6c849b;border-radius:3px;background:#10151d;}
QCheckBox::indicator:checked {background:#54dbec;border:1px solid #54dbec;}
QCheckBox::indicator:disabled {background:#25303c;border:1px solid #40526a;}
QComboBox,QDoubleSpinBox {background:#121a24;border:1px solid #334458;border-radius:5px;padding:4px;selection-background-color:#35536b;}
QComboBox QAbstractItemView {background:#172330;selection-background-color:#35536b;}
QTableWidget {background:#131b25;alternate-background-color:#19232e;gridline-color:#293749;border:1px solid #2a384a;border-radius:5px;}
QHeaderView::section {background:#223040;color:#a9bfd5;border:0;padding:6px;font-weight:600;}
QTabWidget::pane {border:1px solid #29384a;border-radius:8px;}
QTabBar::tab {background:#18222e;color:#a0b4c9;padding:10px 18px;margin-right:3px;border-top-left-radius:7px;border-top-right-radius:7px;}
QTabBar::tab:selected {background:#293b4d;color:#e8f8ff;}
QProgressBar {border:1px solid #35475d;border-radius:5px;background:#101923;text-align:center;height:12px;}
QProgressBar::chunk {background:#54dbec;border-radius:4px;}
QScrollArea {border:none;}
QToolTip {background:#203244;color:#fff;border:1px solid #42617e;}
"""
pg.setConfigOptions(antialias=True, background="#131b25", foreground="#9fb2c9")

def label(text, name=None):
    w = Q.QLabel(text)
    if name: w.setObjectName(name)
    return w

def panel():
    f = Q.QFrame()
    f.setObjectName("panel")
    return f

def cell(text):
    item = Q.QTableWidgetItem(str(text))
    item.setFlags(item.flags() & ~QtCore.Qt.ItemFlag.ItemIsEditable)
    return item

def fmt(x, signed=False):
    if x is None: return "—"
    return f"{x:+.2f}%" if signed else f"{x:.2f}%"

def set_cell(table, row, col, text, color=None):
    item = table.item(row, col)
    if item is None:
        item = cell(text)
        table.setItem(row, col, item)
    elif item.text() != text:
        item.setText(text)
    if color: item.setForeground(QtGui.QColor(color))

@dataclass
class DeviceState:
    snap: object
    roles: list
    history: deque = field(default_factory=deque)
    zones: list = field(default_factory=list)
    alias: str = ""
    connected: bool = True

class DeviceCard(Q.QFrame):
    def __init__(self, state, role_changed):
        super().__init__()
        self.setObjectName("panel")
        self.state = state
        self.role_changed = role_changed
        layout = Q.QVBoxLayout(self)
        layout.setContentsMargins(14, 12, 14, 12)
        layout.setSpacing(8)
        head = Q.QHBoxLayout()
        self.alias = Q.QLineEdit(state.alias)
        self.alias.setStyleSheet("QLineEdit{background:#111b26;border:1px solid #334458;border-radius:5px;padding:5px;font-size:15px;font-weight:600;}")
        self.alias.setToolTip(tr("Nombre de sesión; mueve una palanca para identificarla y escribe Izquierdo o Derecho."))
        self.alias.textChanged.connect(lambda s: setattr(state, "alias", s))
        head.addWidget(self.alias, 1)
        self.connection = label(tr("● Conectado"), "status")
        head.addWidget(self.connection)
        layout.addLayout(head)
        self.info = label(tr('{0}  ·  ID SDL {1}', state.snap.name, state.snap.key), "subtitle")
        self.info.setWordWrap(True)
        layout.addWidget(self.info)
        upper = Q.QHBoxLayout()
        self.plot = pg.PlotWidget()
        self.plot.setMinimumSize(180, 185)
        self.plot.setMaximumHeight(195)
        self.plot.setXRange(-100,100,padding=.015)
        self.plot.setYRange(-100,100,padding=.015)
        self.plot.setMouseEnabled(x=False,y=False)
        self.plot.setMenuEnabled(False)
        self.plot.setAspectLocked(False)
        self.plot.showGrid(x=True,y=True,alpha=.2)
        self.plot.setLabel("bottom",tr("X asignado (%)"))
        self.plot.setLabel("left",tr("Y asignado (%)"))
        for angle in (0,90):
            self.plot.addItem(pg.InfiniteLine(pos=0,angle=angle,pen=pg.mkPen("#637991",style=QtCore.Qt.PenStyle.DashLine)))
        self.zone = self.plot.plot(pen=pg.mkPen("#61d5a2",width=1.5))
        self.dot = self.plot.plot([],[],pen=None,symbol="o",symbolSize=11,symbolBrush="#54dbec",symbolPen=None)
        upper.addWidget(self.plot, 3)
        detail = Q.QVBoxLayout()
        detail.setSpacing(3)
        detail.addWidget(label(tr("POSICIÓN X / Y"),"muted"))
        self.xy = label("—","section")
        self.xy.setWordWrap(True)
        detail.addWidget(self.xy)
        detail.addWidget(label(tr("Desviación radial"),"muted"))
        self.radial = label("—","section")
        detail.addWidget(self.radial)
        detail.addWidget(label(tr("Botones activos"),"muted"))
        self.buttons = label("—","section")
        self.buttons.setWordWrap(True)
        detail.addWidget(self.buttons)
        detail.addWidget(label(tr("Escala XY"),"muted"))
        self.zoom = Q.QComboBox()
        self.zoom.addItems(["±100%","±10%","±2%"])
        self.zoom.currentIndexChanged.connect(self.change_zoom)
        detail.addWidget(self.zoom)
        detail.addStretch()
        upper.addLayout(detail, 2)
        layout.addLayout(upper)
        n = len(state.roles)
        self.table = Q.QTableWidget(n,5)
        self.table.setHorizontalHeaderLabels([tr("Eje SDL"),tr("Función / centro"),tr("Lectura"),tr("DZ visual"),tr("Estado")])
        self.table.verticalHeader().hide()
        self.table.setAlternatingRowColors(True)
        self.table.setSelectionMode(Q.QAbstractItemView.SelectionMode.NoSelection)
        h=self.table.horizontalHeader()
        h.setSectionResizeMode(Q.QHeaderView.ResizeMode.ResizeToContents)
        h.setSectionResizeMode(1,Q.QHeaderView.ResizeMode.Stretch)
        h.setSectionResizeMode(4,Q.QHeaderView.ResizeMode.Stretch)
        self.table.setMinimumHeight(36 + min(max(n,1),5)*34)
        self.table.setMaximumHeight(40 + min(max(n,1),6)*35)
        self.roles = []
        self.spins = []
        for i, role in enumerate(state.roles):
            self.table.setItem(i,0,cell(i))
            cb = Q.QComboBox()
            for key in ROLES:
                cb.addItem(tr(key), key)
            cb.setCurrentIndex(cb.findData(role))
            cb.currentIndexChanged.connect(lambda index, a=i, combo=cb: self.change_role(a,combo.itemData(index)))
            self.table.setCellWidget(i,1,cb)
            self.roles.append(cb)
            self.table.setItem(i,2,cell("—"))
            sp = Q.QDoubleSpinBox()
            sp.setRange(0,100)
            sp.setDecimals(1)
            sp.setSingleStep(.1)
            sp.setSuffix("%")
            sp.setValue(state.zones[i])
            sp.setToolTip(tr("Umbral de visualización. No cambia la zona muerta real."))
            sp.valueChanged.connect(lambda val,a=i: self.change_zone(a,val))
            self.table.setCellWidget(i,3,sp)
            self.spins.append(sp)
            self.table.setItem(i,4,cell("—"))
            self.table.setRowHeight(i,34)
        layout.addWidget(self.table)
        tip = label(tr("DZ visual: umbral de comparación por eje, no aplicado al dispositivo."), "subtitle")
        tip.setWordWrap(True)
        layout.addWidget(tip)
        self.refresh()

    def change_zoom(self, index):
        extent = [100,10,2][index]
        self.plot.setXRange(-extent,extent,padding=.015)
        self.plot.setYRange(-extent,extent,padding=.015)

    def change_role(self, axis, value):
        self.state.roles[axis] = value
        self.role_changed()

    def change_zone(self, axis, value):
        self.state.zones[axis] = value

    def set_locked(self, locked):
        for cb in self.roles: cb.setEnabled(not locked)

    def refresh(self):
        s = self.state
        self.connection.setText(tr("● Conectado") if s.connected else tr("● Desconectado"))
        self.connection.setStyleSheet("color:#77e4b1" if s.connected else "color:#f4a271")
        if not s.connected:
            self.dot.setData([],[])
            self.xy.setText(tr("Sin señal"))
            self.radial.setText("—")
            self.buttons.setText("—")
            for i in range(len(s.roles)):
                set_cell(self.table,i,2,"—")
                set_cell(self.table,i,4,tr("Sin señal"),"#8fa4bb")
            return
        for i, value in enumerate(s.snap.axes):
            centered = is_centered(s.roles[i])
            self.spins[i].setEnabled(centered)
            outside = abs(value*100) > s.zones[i]
            set_cell(self.table,i,2,fmt(value*100, True))
            set_cell(self.table,i,4,(tr("Fuera") if outside else tr("Dentro")) if centered else tr("Sin centro"),
                     "#f4bd69" if centered and outside else "#77e4b1" if centered else "#8fa4bb")
        x = next((i for i,r in enumerate(s.roles) if r==ROLES[0]),None)
        y = next((i for i,r in enumerate(s.roles) if r==ROLES[1]),None)
        if x is None or y is None:
            self.dot.setData([],[])
            self.zone.setData([],[])
            self.xy.setText(tr("Asigna X e Y"))
            self.radial.setText("—")
        else:
            px, py = s.snap.axes[x]*100, s.snap.axes[y]*100
            zx, zy = s.zones[x], s.zones[y]
            self.zone.setData([-zx,zx,zx,-zx,-zx],[-zy,-zy,zy,zy,-zy])
            self.dot.setData([px],[py])
            self.xy.setText(f"X {px:+.2f}%\nY {py:+.2f}%")
            self.radial.setText(f"{math.hypot(px,py):.2f}%")
        self.buttons.setText(", ".join(map(str,s.snap.buttons)) or tr("Ninguno"))

class Window(Q.QMainWindow):
    def __init__(self, demo=False, started_by_windows=False, settings_root=None):
        super().__init__()
        self.shutting_down=False
        self.exiting=False
        self.tray_explained=False
        self.setWindowTitle(APP)
        self.resize(1250, 960)
        self.setMinimumSize(850, 650)
        self.demo = demo
        self.states = {}
        self.cards = {}
        self.diagnostic = None
        self.results = {}
        self.result_meta = {}
        self.diag_time = ""
        self.started = time.monotonic()
        self.backend = None
        self.backend_error = None
        try:
            self.backend = DemoBackend() if demo else SDLBackend()
        except Exception as e:
            self.backend_error = str(e)
        root = Q.QWidget()
        self.setCentralWidget(root)
        v = Q.QVBoxLayout(root)
        v.setContentsMargins(18,14,18,14)
        v.setSpacing(10)
        header = Q.QHBoxLayout()
        h = Q.QVBoxLayout()
        h.addWidget(label(APP,"title"))
        h.addWidget(label(tr("Diagnóstico de drift y jitter · Ajuste de ejes · Corrección virtual opcional"),"subtitle"))
        header.addLayout(h,1)
        self.device_count = label(tr("Buscando dispositivos…"),"status")
        header.addWidget(self.device_count)
        self.mode_btn = Q.QPushButton(tr("Usar hardware real") if demo else tr("Modo simulación"))
        self.mode_btn.clicked.connect(self.toggle_mode)
        header.addWidget(self.mode_btn)
        v.addLayout(header)
        diagnostics = panel()
        dh = Q.QVBoxLayout(diagnostics)
        dh.setContentsMargins(12,10,12,10)
        row = Q.QHBoxLayout()
        info = Q.QVBoxLayout()
        self.diag_status = label(tr("Diagnóstico de centrado"),"section")
        self.diag_desc = label(tr("43 s: reposo, recorrido completo y 3 retornos al centro. Confirma las funciones de los ejes antes de iniciar."),"subtitle")
        self.diag_desc.setWordWrap(True)
        info.addWidget(self.diag_status)
        info.addWidget(self.diag_desc)
        row.addLayout(info,1)
        self.demo_control = Q.QComboBox()
        for mode in ("Reposo","Movimiento"):
            self.demo_control.addItem(tr(mode),mode)
        self.demo_control.setVisible(demo)
        self.demo_control.currentIndexChanged.connect(lambda _: self.demo_changed(self.demo_control.currentData()))
        row.addWidget(self.demo_control)
        self.start_btn = Q.QPushButton(tr("Iniciar diagnóstico"))
        self.start_btn.setObjectName("primary")
        self.start_btn.clicked.connect(self.start_diag)
        self.start_btn.setEnabled(False)
        row.addWidget(self.start_btn)
        self.cancel_btn = Q.QPushButton(tr("Cancelar"))
        self.cancel_btn.clicked.connect(lambda: self.cancel_diag(tr("Diagnóstico cancelado.")))
        self.cancel_btn.setEnabled(False)
        row.addWidget(self.cancel_btn)
        dh.addLayout(row)
        self.progress = Q.QProgressBar()
        self.progress.setRange(0,430)
        self.progress.setValue(0)
        self.progress.setTextVisible(False)
        dh.addWidget(self.progress)
        v.addWidget(diagnostics)
        self.tabs = Q.QTabWidget()
        v.addWidget(self.tabs,1)
        monitor = Q.QWidget()
        ml = Q.QVBoxLayout(monitor)
        ml.setContentsMargins(8,8,8,8)
        scroll = Q.QScrollArea()
        scroll.setWidgetResizable(True)
        container = Q.QWidget()
        self.grid = Q.QGridLayout(container)
        self.grid.setContentsMargins(0,0,0,0)
        self.grid.setSpacing(10)
        self.grid.setColumnStretch(0,1)
        self.grid.setColumnStretch(1,1)
        self.grid.setAlignment(QtCore.Qt.AlignmentFlag.AlignTop)
        self.empty = label(tr("Conecta tus joysticks USB. Si ya están conectados, verifica joy.cpl en Windows."),"section")
        self.empty.setWordWrap(True)
        self.grid.addWidget(self.empty,0,0,1,2)
        scroll.setWidget(container)
        ml.addWidget(scroll,5)
        history = panel()
        hv = Q.QVBoxLayout(history)
        hv.setContentsMargins(12,8,12,8)
        control = Q.QHBoxLayout()
        control.addWidget(label(tr("Historial en vivo"),"section"))
        control.addStretch()
        self.history_device = Q.QComboBox()
        self.history_device.setMinimumWidth(170)
        self.history_device.currentIndexChanged.connect(self.rebuild_history)
        control.addWidget(self.history_device)
        self.history_seconds = Q.QComboBox()
        self.history_seconds.addItems([tr("10 segundos"),tr("30 segundos"),tr("60 segundos")])
        self.history_seconds.setCurrentIndex(1)
        control.addWidget(self.history_seconds)
        self.history_zoom = Q.QComboBox()
        self.history_zoom.addItems(["Y ±100%","Y ±10%","Y ±2%"])
        self.history_zoom.currentIndexChanged.connect(self.history_scale)
        control.addWidget(self.history_zoom)
        export = Q.QPushButton(tr("Exportar historial CSV"))
        export.clicked.connect(self.export_history)
        control.addWidget(export)
        hv.addLayout(control)
        self.history_plot = pg.PlotWidget()
        self.history_plot.setMinimumHeight(120)
        self.history_plot.setLabel("bottom",tr("Tiempo relativo (s)"))
        self.history_plot.setLabel("left",tr("Eje (%)"))
        self.history_plot.showGrid(x=True,y=True,alpha=.2)
        self.history_plot.setYRange(-100,100,padding=.03)
        self.history_plot.setMenuEnabled(False)
        self.history_plot.setMouseEnabled(x=False,y=False)
        self.history_plot.addLegend(offset=(8,8), colCount=4)
        hv.addWidget(self.history_plot,1)
        self.curves = []
        ml.addWidget(history,2)
        self.tabs.addTab(monitor,tr("Monitor"))
        results = Q.QWidget()
        rl = Q.QVBoxLayout(results)
        rh = Q.QHBoxLayout()
        self.result_status = label(tr("Sin diagnóstico todavía."),"section")
        rh.addWidget(self.result_status,1)
        self.apply_btn = Q.QPushButton(tr("Usar DZ solo en monitor"))
        self.apply_btn.clicked.connect(self.apply_zones)
        self.apply_btn.setEnabled(False)
        rh.addWidget(self.apply_btn)
        self.save_result = Q.QPushButton(tr("Exportar diagnóstico CSV"))
        self.save_result.clicked.connect(self.export_results)
        self.save_result.setEnabled(False)
        rh.addWidget(self.save_result)
        rl.addLayout(rh)
        self.result_table = Q.QTableWidget(0,11)
        self.result_table.setHorizontalHeaderLabels([tr("Dispositivo"),tr("Eje"),tr("Función"),tr("Centro"),tr("Jitter P95−P05"),tr("Retorno"),tr("Pico absoluto"),tr("DZ sugerida"),tr("Mín."),tr("Máx."),tr("Evaluación")])
        self.result_table.verticalHeader().hide()
        self.result_table.setAlternatingRowColors(True)
        self.result_table.horizontalHeader().setSectionResizeMode(Q.QHeaderView.ResizeMode.ResizeToContents)
        self.result_table.horizontalHeader().setStretchLastSection(True)
        rl.addWidget(self.result_table,1)
        note = label(tr("Lecturas en % del recorrido por semieje. Centro = mediana del reposo. Jitter = P95−P05. Retorno = peor mediana de los 3 ciclos. DZ = pico absoluto observado + 0,5 puntos porcentuales, redondeado hacia arriba. Umbrales heurísticos: deriva ≥ 0,5%, jitter ≥ 0,5%, retorno ≥ 1%. Si DZ ≥ 10% o recorrido incompleto, revisa asignación y repite la prueba. No es una calibración ni certificación del hardware."),"muted")
        note.setWordWrap(True)
        rl.addWidget(note)
        self.tabs.addTab(results,tr("Diagnóstico"))
        self.correction=CorrectionPanel(self)
        self.tabs.addTab(self.correction,tr("Corrección / vJoy"))
        self.statusBar().showMessage(tr("Monitor físico de solo lectura · salida virtual desactivada por defecto"))
        self.startup_panel=StartupPanel(self,settings_root,started_by_windows)
        self.tabs.addTab(self.startup_panel,tr("Inicio y bandeja"))
        self.tray_controller=TrayController(self)
        self.timer = QtCore.QTimer(self)
        self.timer.setTimerType(QtCore.Qt.TimerType.PreciseTimer)
        self.timer.timeout.connect(self.sample)
        self.timer.start(16)
        self.ui_timer = QtCore.QTimer(self)
        self.ui_timer.timeout.connect(self.refresh)
        self.ui_timer.start(50)
        if self.backend_error:
            self.empty.setText(tr("No se pudo iniciar SDL: ") + self.backend_error + tr("\nPuedes activar el modo simulación."))

    def toggle_mode(self):
        self.startup_panel.cancel_pending()
        if self.correction.feeder: self.correction.stop(tr("Cambio de modo."))
        if self.diagnostic: self.cancel_diag(tr("Modo cambiado; diagnóstico cancelado."))
        for slot in self.correction.slots:
            slot.device.clear();slot.device.addItem(tr("Selecciona una palanca"),None)
        if self.backend: self.backend.close()
        self.demo = not self.demo
        self.backend = None
        self.backend_error = None
        try:
            self.backend = DemoBackend() if self.demo else SDLBackend()
        except Exception as e:
            self.backend_error = str(e)
        for card in self.cards.values():
            self.grid.removeWidget(card)
            card.deleteLater()
        self.cards.clear()
        self.states.clear()
        self.results.clear()
        self.result_meta.clear()
        self.result_table.setRowCount(0)
        self.result_status.setText(tr("Sin diagnóstico todavía."))
        self.apply_btn.setEnabled(False)
        self.save_result.setEnabled(False)
        self.history_device.clear()
        self.empty.setText(tr("Conecta tus joysticks USB.") if not self.backend_error else tr("Error SDL: ")+self.backend_error)
        self.empty.show()
        self.mode_btn.setText(tr("Usar hardware real") if self.demo else tr("Modo simulación"))
        self.demo_control.setVisible(self.demo)
        self.demo_control.setCurrentIndex(0)
        self.progress.setValue(0)
        self.diag_status.setText(tr("Diagnóstico de centrado"))
        self.diag_desc.setText(tr("43 s: reposo, recorrido completo y 3 retornos al centro."))
        self.sample()
        self.correction.refresh()

    def demo_changed(self, value):
        if self.demo and self.backend: self.backend.mode = value

    def roles_changed(self):
        self.apply_btn.setEnabled(False)
        self.statusBar().showMessage(tr("Asignación de ejes modificada; repite el diagnóstico antes de aplicar sugerencias."))

    def sample(self):
        if not self.backend: return
        now = time.monotonic()
        try:
            snaps = self.backend.poll()
        except Exception as e:
            self.statusBar().showMessage(tr("Error leyendo SDL: ") + str(e))
            if self.diagnostic: self.cancel_diag(tr("Error de lectura; diagnóstico cancelado."))
            if self.correction.feeder: self.correction.stop(tr("Error de lectura SDL; salida detenida."))
            for s in self.states.values(): s.connected = False
            return
        snaps = [s for s in snaps if s.axes]
        found = {s.key for s in snaps}
        for key,s in self.states.items():
            s.connected = key in found
        for snap in snaps:
            if snap.key not in self.states:
                roles = default_roles(len(snap.axes))
                s = DeviceState(snap,roles,zones=[2.0]*len(roles),alias=f"Joystick {len(self.states)+1}")
                self.states[snap.key] = s
                card = DeviceCard(s,self.roles_changed)
                self.cards[snap.key] = card
                idx = len(self.cards)-1
                self.grid.addWidget(card,idx//2,idx%2)
                self.history_device.addItem(f"{s.alias} · SDL {snap.key}",snap.key)
                self.empty.hide()
            s = self.states[snap.key]
            if len(s.roles) != len(snap.axes):
                s.connected = False
                continue
            s.snap = snap
            s.history.append((now, datetime.now(timezone.utc).isoformat(timespec="milliseconds"), snap.axes))
        for s in self.states.values():
            while s.history and now-s.history[0][0] > MAX_HISTORY:
                s.history.popleft()
        if not self.diagnostic:
            expired = [k for k,s in self.states.items() if not s.connected and not s.history]
            for k in expired:
                card = self.cards.pop(k)
                self.grid.removeWidget(card)
                card.deleteLater()
                self.states.pop(k)
                i = self.history_device.findData(k)
                if i >= 0: self.history_device.removeItem(i)
            if expired:
                for i, card in enumerate(self.cards.values()):
                    self.grid.addWidget(card,i//2,i%2)
                self.empty.setVisible(not self.cards)
        if self.diagnostic:
            active = {k:s.snap.axes for k,s in self.states.items() if s.connected}
            if set(active) != set(self.diagnostic.roles):
                self.cancel_diag(tr("Cambió la conexión USB. Vuelve a iniciar la prueba."))
            elif phase_at(now-self.diagnostic.started)[0] == "done":
                self.finish_diag()
            else:
                self.diagnostic.feed(now,active)
        self.correction.feed()

    def refresh(self):
        if not self.isVisible() and self.tray_controller.available and not self.diagnostic:
            # Muestreo y salida siguen a ~60 Hz; no renderizar gráficas ocultas.
            self.correction.refresh()
            self.startup_panel.tick()
            self.tray_controller.update()
            return
        active = sum(s.connected for s in self.states.values())
        self.device_count.setText((tr("SIMULACIÓN · ") if self.demo else "") + tr("{0} dispositivo(s)",active))
        if self.backend_error: self.device_count.setText(tr("SDL no disponible"))
        for card in self.cards.values(): card.refresh()
        for i in range(self.history_device.count()):
            k = self.history_device.itemData(i)
            if k in self.states:
                caption = f"{self.states[k].alias} · SDL {k}"
                if self.history_device.itemText(i) != caption:
                    self.history_device.setItemText(i,caption)
        self.start_btn.setEnabled(active>0 and not self.diagnostic and not self.correction.feeder)
        if self.diagnostic:
            elapsed = time.monotonic()-self.diagnostic.started
            phase,i,record,remain = phase_at(elapsed)
            self.progress.setValue(min(430,int(elapsed*10)))
            if phase=="rest":
                self.diag_status.setText(tr('1/3 · Reposo · {0} s', math.ceil(remain)))
                self.diag_desc.setText(tr("Suelta ambas palancas completamente. No toques los ejes centrados."))
            elif phase=="travel":
                self.diag_status.setText(tr('2/3 · Recorrido · {0} s', math.ceil(remain)))
                self.diag_desc.setText(tr("Mueve X, Y, giro y slider de ambos joysticks lentamente a todos sus extremos."))
            elif phase=="return":
                self.diag_status.setText(tr('3/3 · Retorno {0}/3 · {1} s', i + 1, math.ceil(remain)))
                self.diag_desc.setText(tr("QUIETO: registrando centro.") if record else tr("Mueve y suelta ambas palancas antes de los últimos 2 segundos."))
            if self.demo:
                self.backend.mode = "Movimiento" if phase=="travel" or (phase=="return" and remain>3.5) else "Reposo"
        self.refresh_history()
        self.correction.refresh()
        self.startup_panel.tick()
        self.tray_controller.update()

    def rebuild_history(self, *_):
        for curve in self.curves: self.history_plot.removeItem(curve)
        self.curves.clear()
        key = self.history_device.currentData()
        state = self.states.get(key)
        if not state: return
        for i in range(len(state.roles)):
            self.curves.append(self.history_plot.plot(pen=pg.mkPen(COLORS[i%len(COLORS)],width=1.4),name=tr('Eje {0}', i)))

    def history_scale(self,index):
        extent = [100,10,2][index]
        self.history_plot.setYRange(-extent,extent,padding=.03)

    def refresh_history(self):
        key = self.history_device.currentData()
        state = self.states.get(key)
        if not state or not state.history:
            for c in self.curves: c.setData([],[])
            return
        now = time.monotonic()
        seconds = [10,30,60][self.history_seconds.currentIndex()]
        data = [(t,a) for t,_,a in state.history if now-t<=seconds]
        if not data:
            for c in self.curves: c.setData([],[])
            return
        timestamps = np.asarray([t-now for t,_ in data])
        axes = np.asarray([a for _,a in data])*100
        self.history_plot.setXRange(-seconds,0,padding=0)
        for i, curve in enumerate(self.curves):
            curve.setData(timestamps,axes[:,i])

    def start_diag(self):
        if self.correction.feeder: return
        self.startup_panel.cancel_pending()
        devices = {k:s.roles for k,s in self.states.items() if s.connected and s.roles}
        if not devices: return
        for k, roles in devices.items():
            if roles.count(ROLES[0]) != 1 or roles.count(ROLES[1]) != 1:
                Q.QMessageBox.warning(self,APP,tr('Asigna exactamente un eje X y uno Y en {0}.', self.states[k].alias))
                return
        reply = Q.QMessageBox.question(self,APP,tr("Confirma que las funciones de ejes corresponden a tus palancas.\nAl iniciar, deja ambos joysticks en reposo durante 10 segundos. Después sigue las instrucciones en pantalla.\n\n¿Comenzar?"))
        if reply != Q.QMessageBox.StandardButton.Yes: return
        self.diagnostic = Diagnostic(time.monotonic(),devices)
        self.tabs.setCurrentIndex(0)
        self.progress.setValue(0)
        for card in self.cards.values(): card.set_locked(True)
        self.start_btn.setEnabled(False)
        self.cancel_btn.setEnabled(True)
        self.mode_btn.setEnabled(False)
        self.demo_control.setEnabled(False)
        if self.demo: self.backend.mode = "Reposo"

    def unlock(self):
        for card in self.cards.values(): card.set_locked(False)
        self.cancel_btn.setEnabled(False)
        self.mode_btn.setEnabled(True)
        self.demo_control.setEnabled(True)

    def cancel_diag(self,message):
        self.diagnostic = None
        self.progress.setValue(0)
        self.diag_status.setText(message)
        self.diag_desc.setText(tr("No se guardaron datos de esta prueba."))
        self.unlock()
        if self.demo: self.backend.mode = self.demo_control.currentData()

    def finish_diag(self):
        diagnostic = self.diagnostic
        self.diagnostic = None
        self.results = diagnostic.finish()
        self.diag_time = datetime.now(timezone.utc).isoformat(timespec="seconds")
        self.result_meta = {k:(self.states[k].alias,self.states[k].snap.name,self.states[k].snap.guid,diagnostic.roles[k]) for k in self.results}
        self.unlock()
        if self.demo: self.backend.mode = self.demo_control.currentData()
        self.progress.setValue(430)
        self.diag_status.setText(tr("Diagnóstico finalizado"))
        self.diag_desc.setText(tr("Revisa los resultados y exporta el informe si lo necesitas."))
        self.result_status.setText(tr("Resultado de la prueba") + (tr(" · SIMULADO") if self.demo else ""))
        self.result_table.setRowCount(sum(len(x) for x in self.results.values()))
        row=0
        for k,results in self.results.items():
            alias,name,guid,roles = self.result_meta[k]
            for i,r in enumerate(results):
                for c,value in enumerate([f"{alias} (SDL {k})",i,tr(roles[i]),fmt(r.center_pct,True),fmt(r.jitter_pct),
                                          fmt(r.return_error_pct),fmt(r.max_abs_pct),fmt(r.deadzone_pct),fmt(r.low_pct,True),
                                          fmt(r.high_pct,True),translated_status(r.status)]):
                    set_cell(self.result_table,row,c,str(value), "#f4bd69" if c==10 and r.status!="Estable en prueba" else None)
                row+=1
        self.apply_btn.setEnabled(True)
        self.save_result.setEnabled(True)
        self.tabs.setCurrentIndex(1)

    def apply_zones(self):
        for k, rows in self.results.items():
            if k not in self.states or not self.states[k].connected: continue
            if tuple(self.states[k].roles)!=self.result_meta[k][3]: continue
            for i,r in enumerate(rows):
                if r.deadzone_pct is not None:
                    self.cards[k].spins[i].setValue(r.deadzone_pct)
        self.statusBar().showMessage(tr("Umbrales visuales actualizados. No se modificó el hardware ni el juego; para salida virtual usa pestaña Corrección."))
        self.tabs.setCurrentIndex(0)

    def write_csv(self, filename, header, rows):
        path,_ = Q.QFileDialog.getSaveFileName(self,tr("Guardar CSV"),filename,"CSV (*.csv)")
        if not path: return
        if not path.lower().endswith(".csv"): path += ".csv"
        try:
            with open(path,"w",encoding="utf-8-sig",newline="") as f:
                writer=csv.writer(f)
                writer.writerow(header)
                writer.writerows(rows)
            self.statusBar().showMessage(tr("CSV guardado: ")+path,10000)
        except (OSError, ValueError) as e:
            Q.QMessageBox.critical(self,APP,tr("No se pudo guardar CSV: ")+str(e))

    def export_history(self):
        # Instantánea del búfer en memoria. Un registro por eje y muestra.
        if not any(s.history for s in self.states.values()):
            Q.QMessageBox.information(self,APP,tr("Todavía no hay muestras.")); return
        rows = []
        for k,s in self.states.items():
            for _,timestamp,axes in s.history:
                for i,value in enumerate(axes):
                    rows.append((timestamp,"simulado" if self.demo else "real",k,s.alias,s.snap.name,s.snap.guid,i,
                                 s.roles[i],f"{value:.6f}",f"{100*value:.4f}"))
        self.write_csv("sticktuner_historial.csv",["utc","origen","id_sdl","alias","dispositivo","guid","eje","funcion_actual","valor_sdl","porcentaje"],rows)

    def export_results(self):
        rows=[]
        for k,results in self.results.items():
            alias,name,guid,roles=self.result_meta[k]
            for i,r in enumerate(results):
                numbers=[r.center_pct,r.jitter_pct,r.return_error_pct,r.max_abs_pct,r.deadzone_pct,r.low_pct,r.high_pct]
                rows.append([self.diag_time,"simulado" if self.demo else "real",k,alias,name,guid,i,roles[i],
                             *["" if n is None else f"{n:.4f}" for n in numbers],r.status])
        self.write_csv("sticktuner_diagnostico.csv",["utc","origen","id_sdl","alias","dispositivo","guid","eje","funcion","centro_pct","jitter_pct","retorno_pct","pico_abs_pct","deadzone_pct","min_pct","max_pct","evaluacion"],rows)

    def exit_completely(self):
        self.exiting=True
        self.close()
        Q.QApplication.instance().quit()

    def shutdown(self):
        if self.shutting_down:return
        self.shutting_down=True
        self.startup_panel.cancel_pending()
        self.startup_panel.save_timer.stop()
        self.startup_panel.save_current()
        self.timer.stop()
        self.ui_timer.stop()
        if self.correction.feeder:self.correction.stop(tr("Cierre completo de StickTuner."))
        if self.backend:self.backend.close()
        self.tray_controller.hide()

    def closeEvent(self,event):
        saving_session=Q.QApplication.instance().isSavingSession()
        if not self.exiting and not saving_session and self.tray_controller.available and self.startup_panel.prefs.close_to_tray:
            self.startup_panel.save_current()
            if self.diagnostic:self.cancel_diag(tr("Diagnóstico cancelado por cierre de ventana."))
            event.ignore();self.hide()
            if not self.tray_explained:
                self.tray_explained=True
                self.tray_controller.notify(tr("La aplicación sigue funcionando. Para salir, usa el menú del icono de la bandeja."))
            return
        self.shutdown()
        super().closeEvent(event)
        if self.exiting or self.tray_controller.available:Q.QApplication.instance().quit()

def main():
    parser=argparse.ArgumentParser(description=APP)
    parser.add_argument("--demo",action="store_true",help=tr("Simula dos joysticks; no usa el hardware."))
    parser.add_argument("--startup",action="store_true",help=tr("Inicio automático de Windows."))
    parser.add_argument("--smoke-test",action="store_true",help=argparse.SUPPRESS)
    parser.add_argument("--language", choices=("es","en"), help="Override UI language for this run / Cambiar idioma para esta ejecución.")
    args=parser.parse_args()
    set_language(args.language or load_language(config_dir()))
    app=Q.QApplication(sys.argv[:1])
    app.setApplicationName(APP)
    qt_translator=QtCore.QTranslator(app)
    if (args.language or load_language(config_dir()))=="es":
        if qt_translator.load("qtbase_es",QtCore.QLibraryInfo.path(QtCore.QLibraryInfo.LibraryPath.TranslationsPath)):
            app.installTranslator(qt_translator)
    app.setStyle("Fusion")
    app.setStyleSheet(STYLE)
    lock=None
    if not args.smoke_test:
        try:
            root=config_dir();root.mkdir(parents=True,exist_ok=True)
            lock=QtCore.QLockFile(str(root/"instance.lock"))
            lock.setStaleLockTime(0)
            if not lock.tryLock(0):
                if not args.startup:Q.QMessageBox.information(None,APP,tr("StickTuner ya está abierto. Revisa el icono de la bandeja."))
                return 0
        except OSError as e:
            Q.QMessageBox.critical(None,APP,tr("No se pudo preparar la sesión local: ")+str(e))
            return 1
    migration_messages=[]
    if not (args.demo or args.smoke_test):
        migration_messages=migrate_legacy(root,legacy_config_dir())
    window=Window(args.demo or args.smoke_test,started_by_windows=args.startup)
    if migration_messages:
        window.startup_panel.migration_notice.setText("\n".join(migration_messages))
        window.startup_panel.migration_notice.show()
    app.aboutToQuit.connect(window.shutdown)
    app.setQuitOnLastWindowClosed(not window.tray_controller.available)
    if not (args.startup and window.startup_panel.prefs.start_hidden and window.tray_controller.available and not args.demo):
        window.show()
    else:
        window.tray_controller.notify(window.startup_panel.status.text() or tr("StickTuner iniciado en la bandeja."))
    if args.smoke_test:
        def validate():
            ok = len(window.states)==2 and len(window.cards)==2 and len(window.curves)==4
            app.exit(0 if ok else 1)
        QtCore.QTimer.singleShot(500,validate)
    result=app.exec()
    if lock:lock.unlock()
    return result

if __name__ == "__main__":
    sys.exit(main())
