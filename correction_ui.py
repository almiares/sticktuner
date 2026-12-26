"""Panel de configuración y salida. Diagnóstico original permanece en señal física."""
from pathlib import Path
from i18n import tr
import time
from PySide6 import QtCore, QtGui, QtWidgets as Q
from correction_core import AxisConfig,SlotConfig,NAMES,capture_centers,read_profile,save_profile,is_t16000
from vjoy_output import VJoyAPI,Feeder,installed_dll,VJoyError

def note(text):
    x=Q.QLabel(text);x.setWordWrap(True);x.setObjectName("subtitle");return x
def title(text):
    x=Q.QLabel(text);x.setObjectName("section");return x
def spin(lo,hi,step,decimals,value,suffix=""):
    w=Q.QDoubleSpinBox();w.setRange(lo,hi);w.setSingleStep(step);w.setDecimals(decimals);w.setSuffix(suffix);w.setValue(value)
    w.setMinimumWidth(65)
    return w
def readonly(text):
    w=Q.QTableWidgetItem(text)
    w.setFlags(w.flags() & ~QtCore.Qt.ItemFlag.ItemIsEditable)
    return w

class SlotPanel(Q.QFrame):
    def __init__(self,id,owner):
        super().__init__()
        self.id=id;self.owner=owner
        self.setObjectName("panel")
        self.setSizePolicy(Q.QSizePolicy.Policy.Expanding,Q.QSizePolicy.Policy.Maximum)
        v=Q.QVBoxLayout(self);v.setContentsMargins(12,7,12,7);v.setSpacing(5)
        h=Q.QHBoxLayout()
        h.addWidget(title(f"vJoy {id} · {tr('Izquierdo') if id==1 else tr('Derecho')}"))
        h.addStretch()
        h.addWidget(Q.QLabel(tr("Origen físico")))
        self.device=Q.QComboBox();self.device.setMinimumWidth(210)
        self.device.addItem(tr("Selecciona una palanca"),None)
        h.addWidget(self.device)
        v.addLayout(h)
        self.state=note(tr("Selecciona un dispositivo. Identifica cada palanca en Monitor antes de conectar la salida."))
        v.addWidget(self.state)
        t=Q.QTableWidget(4,9);self.table=t
        t.setHorizontalHeaderLabels([tr("Eje vJoy"),"SDL",tr("Físico"),tr("Salida"),tr("Centro"),"Deadzone",tr("Ganancia"),tr("Curva"),tr("Invertir")])
        t.verticalHeader().hide();t.setAlternatingRowColors(True)
        t.setSelectionMode(Q.QAbstractItemView.SelectionMode.NoSelection)
        t.horizontalHeader().setSectionResizeMode(Q.QHeaderView.ResizeMode.Stretch)
        t.horizontalHeader().setSectionResizeMode(0,Q.QHeaderView.ResizeMode.ResizeToContents)
        t.setMinimumHeight(151);t.setMaximumHeight(158)
        self.fields=[]
        for i,name in enumerate(NAMES):
            t.setItem(i,0,readonly(tr(name)))
            src=Q.QSpinBox();src.setRange(0,31);src.setValue(i);src.setToolTip(tr("Índice del eje físico SDL (consulta Monitor)."))
            t.setCellWidget(i,1,src)
            t.setItem(i,2,readonly("—"));t.setItem(i,3,readonly("—"))
            center=spin(-25,25,.1,2,0,"%")
            dz=spin(0,50,.1,2,0,"%")
            gain=spin(10,200,5,0,100,"%")
            curve=spin(.3,3,.1,2,1)
            curve.setToolTip(tr("1 = lineal, > 1 = suave cerca del centro, < 1 = más sensible."))
            check=Q.QCheckBox(tr("No"));check.toggled.connect(lambda checked,w=check:w.setText(tr("Sí") if checked else tr("No"))); cb=Q.QWidget();ch=Q.QHBoxLayout(cb);ch.setContentsMargins(0,0,0,0);ch.addWidget(check,0,QtCore.Qt.AlignmentFlag.AlignCenter)
            for col,w in enumerate((center,dz,gain,curve,cb),4):t.setCellWidget(i,col,w)
            if i==3: center.setEnabled(False);dz.setEnabled(False)
            self.fields.append((src,center,dz,gain,curve,check))
            t.setRowHeight(i,30)
        v.addWidget(t)
        controls=Q.QHBoxLayout()
        self.center_btn=Q.QPushButton(tr("Centrar X/Y/giro"))
        self.center_btn.clicked.connect(self.capture)
        self.use_roles_btn=Q.QPushButton(tr("Copiar ejes de Monitor"))
        self.use_roles_btn.clicked.connect(self.use_roles)
        self.use_dz_btn=Q.QPushButton(tr("Copiar DZ diagnóstico"))
        self.use_dz_btn.clicked.connect(self.use_dz)
        self.reset_btn=Q.QPushButton(tr("Restablecer"))
        self.reset_btn.clicked.connect(lambda:self.set_config(SlotConfig()))
        for w in (self.center_btn,self.use_roles_btn,self.use_dz_btn,self.reset_btn): controls.addWidget(w)
        controls.addStretch()
        v.addLayout(controls)
        self.device.currentIndexChanged.connect(self.update_preview)

    def selected(self):
        return self.device.currentData()
    def source_state(self):
        s=self.owner.window.states.get(self.selected())
        return s if s and s.connected else None

    def refresh_devices(self):
        selected=self.selected()
        states=[(k,s) for k,s in self.owner.window.states.items() if s.connected and (is_t16000(s.snap.name) or self.owner.window.demo)]
        options=[(None,tr("Selecciona una palanca"))]+[(k,f"{s.alias} · SDL {k}") for k,s in states]
        prev=[(self.device.itemData(i),self.device.itemText(i)) for i in range(self.device.count())]
        if prev==options:return
        self.device.blockSignals(True)
        self.device.clear()
        for k,caption in options: self.device.addItem(caption,k)
        pos=self.device.findData(selected)
        if selected is None and self.owner.window.demo and len(prev)==1 and len(options)>self.id: self.device.setCurrentIndex(self.id)
        elif pos>=0: self.device.setCurrentIndex(pos)
        self.device.blockSignals(False)

    def config(self):
        return SlotConfig([AxisConfig(src.value(),0. if i==3 else center.value()/100,0. if i==3 else dz.value()/100,gain.value()/100,curve.value(),check.isChecked())
                           for i,(src,center,dz,gain,curve,check) in enumerate(self.fields)])
    def set_config(self,config):
        config.validate()
        for i,(cfg,widgets) in enumerate(zip(config.axes,self.fields)):
            src,center,dz,gain,curve,check=widgets
            src.setValue(cfg.source);center.setValue(cfg.center*100);dz.setValue(cfg.deadzone*100);gain.setValue(cfg.gain*100);curve.setValue(cfg.curve);check.setChecked(cfg.invert)
        self.update_preview()

    def capture(self):
        s=self.source_state()
        if not s:
            self.owner.message(tr("Selecciona un joystick conectado."));return
        try:
            now=time.monotonic()
            samples=[a for t,_,a in s.history if now-t<=1.]
            centers=capture_centers(self.config(),samples)
            for i,val in enumerate(centers): self.fields[i][1].setValue(val*100)
            self.owner.message(tr('vJoy {0}: centro capturado. Slider sin cambios.', self.id),False)
        except ValueError as e:self.owner.message(str(e))

    def use_roles(self):
        s=self.source_state()
        if not s:
            self.owner.message(tr("Selecciona un joystick conectado."));return
        from analysis_core import ROLES
        try:
            indexes=[s.roles.index(role) for role in ROLES[:4]]
            if any(s.roles.count(role)!=1 for role in ROLES[:4]): raise ValueError()
        except ValueError:
            self.owner.message(tr("Asigna X, Y, Giro y Deslizante exactamente una vez en Monitor."));return
        current=self.config()
        for i,index in enumerate(indexes):
            if current.axes[i].source!=index:
                current.axes[i]=AxisConfig(index)
        self.set_config(current)
        self.owner.message(tr("Asignación copiada; se reiniciaron correcciones de ejes reasignados."),False)

    def use_dz(self):
        s=self.source_state();key=self.selected()
        if not s or key not in self.owner.window.results:
            self.owner.message(tr("Primero ejecuta un diagnóstico de esta palanca."));return
        rows=self.owner.window.results[key]
        try:
            cfg=self.config();cfg.validate(len(s.snap.axes))
            metadata=self.owner.window.result_meta[key]
            for c in cfg.axes[:3]:
                r=rows[c.source]
                if r.deadzone_pct is None or r.deadzone_pct>50:
                    raise ValueError(tr("Diagnóstico insuficiente o DZ superior a 50%. Revisa y repite."))
                if not metadata[3][c.source].endswith("(centrado)"):
                    raise ValueError(tr("El eje no fue diagnosticado como centrado."))
            for i,c in enumerate(cfg.axes[:3]): self.fields[i][2].setValue(rows[c.source].deadzone_pct)
            self.owner.message(tr("DZ física copiada como punto de partida conservador; ajusta tras centrar."),False)
        except (IndexError,ValueError) as e:self.owner.message(str(e))

    def update_preview(self,*_):
        s=self.source_state()
        cfg=self.config()
        if not s:
            self.state.setText(tr("Sin origen seleccionado."))
            for i in range(4):
                self.table.item(i,2).setText("—");self.table.item(i,3).setText("—")
            return
        try:
            result=cfg.transform(s.snap.axes)
            self.state.setText(tr('{0} · ID SDL {1} · Botones: {2} · POV: {3}', s.snap.name, s.snap.key, ', '.join(map(str, s.snap.buttons)) or '—', s.snap.hats[0] if s.snap.hats else '—'))
            for i,(c,v) in enumerate(zip(cfg.axes,result)):
                self.table.item(i,2).setText(f"{s.snap.axes[c.source]*100:+.2f}%")
                item=self.table.item(i,3);item.setText(f"{v*100:+.2f}%")
                item.setForeground(QtGui.QColor("#54dbec"))
        except (ValueError,IndexError) as e:
            self.state.setText(str(e))
            for i in range(4):
                self.table.item(i,2).setText("—");self.table.item(i,3).setText("—")

    def locked(self,locked):
        self.device.setEnabled(not locked)
        for i,fields in enumerate(self.fields):
            for k,w in enumerate(fields):w.setEnabled(not locked and not(i==3 and k in (1,2)))
        for w in (self.center_btn,self.use_roles_btn,self.use_dz_btn,self.reset_btn):w.setEnabled(not locked)

class CorrectionPanel(Q.QWidget):
    def __init__(self,window):
        super().__init__()
        self.window=window
        self.feeder=None;self.mapping=[];self.frozen=[]
        self.dll_path=None
        layout=Q.QVBoxLayout(self);layout.setContentsMargins(8,8,8,8);layout.setSpacing(7)
        h=Q.QHBoxLayout()
        self.indicator=title(tr("● CORRECCIÓN EN VISTA PREVIA"))
        self.indicator.setStyleSheet("color:#f4bd69;font-weight:700;")
        h.addWidget(self.indicator,1)
        self.load=Q.QPushButton(tr("Cargar perfil JSON"));self.load.clicked.connect(self.load_profile)
        self.save=Q.QPushButton(tr("Guardar perfil JSON"));self.save.clicked.connect(self.save_profile)
        h.addWidget(self.load);h.addWidget(self.save)
        layout.addLayout(h)
        layout.addWidget(note(tr("La salida se calcula aunque vJoy esté desactivado. Curva 1 = lineal; >1 suaviza el centro; <1 aumenta sensibilidad. Ganancia 100% = normal. Slider se procesa sin centrado ni DZ. Los perfiles no vinculan automáticamente dos dispositivos idénticos.")))
        scroll=Q.QScrollArea();scroll.setWidgetResizable(True)
        body=Q.QWidget();bl=Q.QVBoxLayout(body);bl.setContentsMargins(0,0,0,0)
        self.slots=[SlotPanel(1,self),SlotPanel(2,self)]
        for s in self.slots:bl.addWidget(s)
        bl.addStretch()
        scroll.setWidget(body);layout.addWidget(scroll,1)
        h=Q.QHBoxLayout()
        self.dll_btn=Q.QPushButton(tr("Elegir DLL x64"))
        self.dll_btn.clicked.connect(self.select_dll)
        self.verify_btn=Q.QPushButton(tr("Verificar vJoy 1 y 2"))
        self.verify_btn.clicked.connect(self.verify)
        self.start_btn=Q.QPushButton(tr("Activar salida virtual"))
        self.start_btn.setObjectName("primary");self.start_btn.clicked.connect(self.activate)
        self.stop_btn=Q.QPushButton(tr("Detener salida"));self.stop_btn.clicked.connect(lambda:self.stop(tr("Salida detenida por el usuario.")))
        self.stop_btn.setEnabled(False)
        h.addWidget(self.dll_btn);h.addWidget(self.verify_btn);h.addStretch();h.addWidget(self.start_btn);h.addWidget(self.stop_btn)
        layout.addLayout(h)
        self.message_label=note(tr("Configura vJoy 1 y 2: X, Y, Rz, Slider; 16 botones; 1 POV continuo. La salida exige hardware real."))
        layout.addWidget(self.message_label)
        self.refresh()

    def message(self,text,error=True):
        self.message_label.setText(text)
        self.message_label.setStyleSheet("color:#f4bd69;" if error else "color:#77e4b1;")
        self.window.statusBar().showMessage(text,8000)

    def select_dll(self):
        path,_=Q.QFileDialog.getOpenFileName(self,tr("Selecciona vJoyInterface.dll x64 instalado"),self.dll_path or installed_dll() or "","DLL (vJoyInterface.dll)")
        if path:
            self.dll_path=str(Path(path).resolve());self.message(tr("DLL seleccionada: ")+path,False)
            if hasattr(self.window,"startup_panel"):self.window.startup_panel.user_changed()

    def api(self):
        path=self.dll_path or installed_dll()
        if not path: raise VJoyError(tr("No se encontró vJoyInterface.dll x64. Instala vJoy y elige el DLL instalado."))
        return VJoyAPI(path)

    def verify(self):
        try:
            api=self.api()
            for i in (1,2):api.describe(i)
            self.message(tr("vJoy 1 y 2 disponibles, ejes/botones/POV verificados. No se emitieron señales."),False)
        except Exception as e:self.message(str(e))

    def activate(self,automatic=False):
        if self.window.demo or self.window.diagnostic or self.feeder:return False
        try:
            sources=[s.source_state() for s in self.slots]
            if any(s is None or not is_t16000(s.snap.name) for s in sources):raise ValueError(tr("Selecciona ambos T.16000M físicos."))
            ids=[s.snap.key for s in sources]
            if len(set(ids))!=2:raise ValueError(tr("Selecciona dos palancas físicas distintas."))
            configs=[s.config() for s in self.slots]
            for c,s in zip(configs,sources):c.validate(len(s.snap.axes))
            if automatic:
                if not hasattr(self.window,"startup_panel") or not self.window.startup_panel.may_auto_activate(ids):
                    raise ValueError(tr("La identidad de los dos orígenes no permite activación automática."))
            else:
                confirm=Q.QMessageBox.question(self,tr("Activar salida vJoy"),tr("Se emitirán ejes, botones y POV hacia vJoy 1 y 2.\nConfirma las palancas izquierda/derecha y sus ejes.\nCierra el juego o deja el simulador en un estado seguro para la configuración.\n¿Activar?"))
                if confirm!=Q.QMessageBox.StandardButton.Yes:return False
            feeder=Feeder(self.api());feeder.start()
            self.feeder=feeder;self.mapping=ids;self.frozen=configs
            self.lock(True)
            self.indicator.setText(tr("● SALIDA VIRTUAL ACTIVA · vJoy 1 y 2"))
            self.indicator.setStyleSheet("color:#77e4b1;font-weight:700")
            self.message(tr("Salida activa. Configura tus juegos y herramientas de asignación de controles con los vJoy, no los dispositivos físicos. Si necesitas ocultar los físicos, utiliza HidHide por separado."),False)
            self.feed()
            if self.feeder and hasattr(self.window,"startup_panel"):self.window.startup_panel.output_activated()
            if hasattr(self.window,"tray_controller"):self.window.tray_controller.update()
            return bool(self.feeder)
        except Exception as e:
            self.message(str(e))
            return False

    def lock(self,locked):
        for s in self.slots:s.locked(locked)
        for w in (self.dll_btn,self.verify_btn,self.load,self.start_btn):w.setEnabled(not locked)
        self.stop_btn.setEnabled(locked)
        self.window.mode_btn.setEnabled(not locked)

    def stop(self,reason):
        warnings=[]
        if self.feeder:
            warnings=self.feeder.stop()
            self.feeder=None
        self.mapping=[];self.frozen=[]
        self.lock(False)
        self.indicator.setText(tr("● CORRECCIÓN EN VISTA PREVIA"))
        self.indicator.setStyleSheet("color:#f4bd69;font-weight:700")
        self.message(reason+(" · "+", ".join(warnings)+tr(". Comprueba joy.cpl.") if warnings else ""),bool(warnings))
        if hasattr(self.window,"startup_panel"):self.window.startup_panel.cancel_pending()
        if hasattr(self.window,"tray_controller"):
            self.window.tray_controller.update()
            if not self.window.isVisible() and not self.window.shutting_down:self.window.tray_controller.notify(reason)

    def feed(self):
        if not self.feeder:return
        try:
            pending=[]
            for i,(key,cfg) in enumerate(zip(self.mapping,self.frozen),1):
                s=self.window.states.get(key)
                if s is None or not s.connected or not is_t16000(s.snap.name):
                    raise VJoyError(tr("Se desconectó o cambió un origen físico. No se reconectará automáticamente."))
                pending.append((i,cfg.transform(s.snap.axes),s.snap.buttons,s.snap.hats[0] if s.snap.hats else (0,0)))
            for args in pending:self.feeder.send(*args)
        except Exception as e:self.stop(tr("Salida detenida: ")+str(e))

    def refresh(self):
        for s in self.slots:s.refresh_devices();s.update_preview()
        self.start_btn.setEnabled(not self.window.demo and not self.window.diagnostic and not self.feeder)
        self.verify_btn.setEnabled(not self.window.demo and not self.feeder)
        self.dll_btn.setEnabled(not self.feeder)

    def save_profile(self):
        path,_=Q.QFileDialog.getSaveFileName(self,tr("Guardar perfil de ambos joysticks"),str(Path.home()/"sticktuner_perfil.json"),tr("Perfil JSON (*.json)"))
        if not path:return
        if not path.lower().endswith(".json"):path+=".json"
        try:
            if self.feeder:configs=self.frozen
            else:configs=[s.config() for s in self.slots]
            save_profile(path,configs);self.message(tr("Perfil guardado: ")+path,False)
            if hasattr(self.window,"startup_panel"):self.window.startup_panel.save_current()
        except (ValueError,OSError) as e:self.message(str(e))

    def load_profile(self):
        if self.feeder:return
        path,_=Q.QFileDialog.getOpenFileName(self,tr("Cargar perfil"),str(Path.home()),tr("Perfil JSON (*.json)"))
        if not path:return
        try:
            configs=read_profile(path)
            for s,c in zip(self.slots,configs):s.set_config(c)
            self.message(tr("Perfil cargado. Selecciona manualmente las palancas correctas antes de activar."),False)
            if hasattr(self.window,"startup_panel"):self.window.startup_panel.user_changed()
        except (ValueError,OSError,TypeError) as e:self.message(str(e))
