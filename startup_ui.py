"""Inicio, recuperación de sesión y bandeja. Nunca adivina el lado físico."""
from pathlib import Path
from i18n import tr, LANGUAGES, get_language, save_language, load_language
import os
import time
from PySide6 import QtCore,QtGui,QtWidgets as Q
from correction_ui import title,note
from startup_core import Preferences,Session,config_dir,resolve_sources,registered_startup,set_startup,legacy_startup_registered

WAIT_SECONDS=30

def tray_icon(active=False):
    pix=QtGui.QPixmap(64,64);pix.fill(QtCore.Qt.GlobalColor.transparent)
    p=QtGui.QPainter(pix);p.setRenderHint(QtGui.QPainter.RenderHint.Antialiasing)
    p.setPen(QtCore.Qt.PenStyle.NoPen);p.setBrush(QtGui.QColor("#142331"))
    p.drawRoundedRect(2,2,60,60,15,15)
    pen=QtGui.QPen(QtGui.QColor("#54dbec"),4)
    pen.setCapStyle(QtCore.Qt.PenCapStyle.RoundCap);p.setPen(pen)
    p.drawEllipse(13,13,38,38)
    p.drawLine(32,8,32,19);p.drawLine(32,45,32,56)
    p.drawLine(8,32,19,32);p.drawLine(45,32,56,32)
    p.drawLine(32,32,42,22)
    p.setPen(QtCore.Qt.PenStyle.NoPen);p.setBrush(QtGui.QColor("#54dbec"));p.drawEllipse(28,28,8,8)
    p.setPen(QtCore.Qt.PenStyle.NoPen);p.setBrush(QtGui.QColor("#77e4b1" if active else "#f4bd69"));p.drawEllipse(47,6,10,10)
    p.end()
    return QtGui.QIcon(pix)

class TrayController:
    def __init__(self,window):
        self.window=window
        self.available=Q.QSystemTrayIcon.isSystemTrayAvailable()
        self.tray=None
        window.setWindowIcon(tray_icon())
        if not self.available:return
        self.tray=Q.QSystemTrayIcon(tray_icon(),window)
        self.menu=Q.QMenu(window)
        action=self.menu.addAction(tr("Abrir StickTuner"))
        action.triggered.connect(self.show_window)
        self.stop_action=self.menu.addAction(tr("Detener salida virtual"))
        self.stop_action.triggered.connect(lambda:window.correction.stop(tr("Salida detenida desde la bandeja.")))
        self.stop_action.setEnabled(False)
        self.menu.addSeparator()
        exit_action=self.menu.addAction(tr("Salir completamente"))
        exit_action.triggered.connect(window.exit_completely)
        self.tray.setContextMenu(self.menu)
        self.tray.activated.connect(self.on_activated)
        self.tray.setToolTip(tr("StickTuner · Vista previa"))
        self.tray.show()

    def on_activated(self,reason):
        if reason in (Q.QSystemTrayIcon.ActivationReason.Trigger,Q.QSystemTrayIcon.ActivationReason.DoubleClick):
            self.show_window()

    def show_window(self):
        self.window.showNormal();self.window.raise_();self.window.activateWindow()

    def notify(self,text):
        if self.tray and self.tray.supportsMessages():
            self.tray.showMessage("StickTuner",text,QtWidgets_icon(),5000)

    def update(self):
        if not self.tray:return
        active=bool(self.window.correction.feeder)
        if self.stop_action.isEnabled()!=active:
            self.tray.setIcon(tray_icon(active))
            self.tray.setToolTip(tr("StickTuner · Salida vJoy activa") if active else tr("StickTuner · Vista previa"))
            self.stop_action.setEnabled(active)

    def hide(self):
        if self.tray:self.tray.hide()

def QtWidgets_icon():
    return Q.QSystemTrayIcon.MessageIcon.Information

class StartupPanel(Q.QWidget):
    def __init__(self,window,root=None,started_by_windows=False):
        super().__init__()
        self.window=window
        self.root=Path(root) if root is not None else config_dir()
        self.started_by_windows=started_by_windows
        self.pref_path=self.root/"preferences.json"
        self.session_path=self.root/"last_session.json"
        self.prefs=Preferences();self.session=None
        self.restoring=False
        self.restore_pending=False
        self.auto_pending=False
        self.auto_ids=None;self.auto_at=0.
        self.deadline=time.monotonic()+WAIT_SECONDS
        self.load_warnings=[]
        try:self.prefs=Preferences.load(self.pref_path)
        except (ValueError,OSError,TypeError) as e:self.load_warnings.append(tr("Preferencias: ")+str(e))
        try:self.session=Session.load(self.session_path)
        except (ValueError,OSError,TypeError) as e:self.load_warnings.append(tr("Última sesión: ")+str(e))
        if os.name=="nt":
            try:self.prefs.autostart=registered_startup()
            except OSError as e:self.load_warnings.append(tr("Inicio Windows: ")+str(e))
        layout=Q.QVBoxLayout(self);layout.setContentsMargins(16,13,16,13);layout.setSpacing(11)
        layout.addWidget(title(tr("Inicio y bandeja del sistema")))
        lang_row=Q.QHBoxLayout()
        lang_row.addWidget(Q.QLabel(tr("Idioma / Language")))
        self.language=Q.QComboBox()
        for code,name in LANGUAGES.items(): self.language.addItem(name,code)
        self.language.setCurrentIndex(self.language.findData(get_language()))
        self.language.currentIndexChanged.connect(self.language_changed)
        lang_row.addWidget(self.language);lang_row.addStretch()
        layout.addLayout(lang_row)

        layout.addWidget(note(tr("Configura el comportamiento de StickTuner al iniciar sesión en Windows y cuando cierras su ventana.")))
        self.box=Q.QFrame();self.box.setObjectName("panel")
        grid=Q.QVBoxLayout(self.box);grid.setContentsMargins(14,14,14,14);grid.setSpacing(12)
        self.checks={}
        for key,caption,desc in [
            ("autostart",tr("Iniciar con Windows"),tr("Inicia al entrar en tu cuenta de Windows; no requiere una tarea ni servicio elevado.")),
            ("restore",tr("Restaurar última configuración"),tr("Recupera los parámetros y, cuando las identidades coinciden, la asignación izquierda/derecha.")),
            ("auto_output",tr("Activar salida virtual automáticamente"),tr("Requiere ambos T.16000M reconocidos de forma única y un perfil válido. No se activa en modo simulación.")),
            ("start_hidden",tr("Iniciar en la bandeja con Windows"),tr("Oculta la ventana al inicio automático; conserva la aplicación y su salida en segundo plano.")),
            ("close_to_tray",tr("Minimizar a la bandeja al cerrar con X"),tr("La salida vJoy sigue funcionando. Usa Salir completamente en el menú de la bandeja para detenerla.")),
        ]:
            cb=Q.QCheckBox(caption);cb.setChecked(getattr(self.prefs,key));self.checks[key]=cb;grid.addWidget(cb)
            grid.addWidget(note(desc))
        self.checks["autostart"].setEnabled(os.name=="nt")
        self.checks["auto_output"].setEnabled(self.checks["restore"].isChecked())
        self.checks["restore"].toggled.connect(self.checks["auto_output"].setEnabled)
        layout.addWidget(self.box)
        controls=Q.QHBoxLayout()
        self.apply=Q.QPushButton(tr("Guardar preferencias"));self.apply.setObjectName("primary");self.apply.clicked.connect(self.apply_preferences)
        controls.addWidget(self.apply)
        self.save=Q.QPushButton(tr("Guardar configuración de inicio ahora"));self.save.clicked.connect(lambda:self.save_current(explicit=True))
        controls.addWidget(self.save);controls.addStretch()
        self.exit_btn=Q.QPushButton(tr("Salir completamente"));self.exit_btn.clicked.connect(self.window.exit_completely)
        controls.addWidget(self.exit_btn);layout.addLayout(controls)
        self.migration_notice=note("");self.migration_notice.hide()
        try:
            if legacy_startup_registered():
                layout.addWidget(note(tr("HOSAS Monitor conserva una entrada de inicio con Windows. Desactívala en la aplicación anterior antes de habilitar la de StickTuner. No ejecutes ambos a la vez.")))
        except OSError:
            pass
        layout.addWidget(self.migration_notice)
        self.resume_info=note("");layout.addWidget(self.resume_info)
        self.status=note("");layout.addWidget(self.status)
        layout.addWidget(note(tr("Los perfiles JSON de la versión anterior siguen siendo compatibles. Los ajustes de inicio se guardan localmente en ")+str(self.root)+"."))
        layout.addStretch()
        self.save_timer=QtCore.QTimer(self);self.save_timer.setSingleShot(True);self.save_timer.setInterval(700)
        self.save_timer.timeout.connect(self.save_current)
        self.refresh_summary()
        if self.load_warnings:self.message(" · ".join(self.load_warnings),True)
        if self.prefs.restore and self.session and not self.window.demo:
            self.restoring=True
            try:
                for panel,cfg in zip(self.window.correction.slots,self.session.configs):panel.set_config(cfg)
                self.window.correction.dll_path=self.session.dll_path
            finally:self.restoring=False
            identities=self.session.identities
            self.restore_pending=bool(all(identities) and len(set(identities))==2)
            self.auto_pending=self.restore_pending and self.prefs.auto_output
            if self.restore_pending:self.message(tr("Perfil anterior cargado. Esperando identificar ambas palancas…"))
            else:self.message(tr("Perfil anterior cargado; identidad no verificable. Selecciona las dos palancas y activa manualmente."),True)
        elif self.prefs.restore and not self.window.demo and not self.load_warnings:
            self.message(tr("Aún no existe una configuración de inicio; selecciona ambas palancas y guarda."))
        for slot in self.window.correction.slots:
            slot.device.currentIndexChanged.connect(self.user_changed)
            for src,center,dz,gain,curve,check in slot.fields:
                for w in (src,center,dz,gain,curve):w.valueChanged.connect(self.user_changed)
                check.toggled.connect(self.user_changed)

    def language_changed(self,_):
        choice=self.language.currentData()
        try:
            save_language(self.root,choice)
        except (ValueError,OSError) as e:
            self.language.blockSignals(True)
            self.language.setCurrentIndex(self.language.findData(load_language(self.root)))
            self.language.blockSignals(False)
            self.message(tr("No se pudo guardar idioma: ")+str(e),True)
            return
        # Don't restart or interrupt virtual output without the user's action.
        self.message(tr("Idioma guardado. Sal completamente de StickTuner y vuelve a abrirlo para aplicar el cambio. La salida virtual no se detiene automáticamente."))

    def message(self,text,error=False,notify=False):
        self.status.setText(text)
        self.status.setStyleSheet("color:#f4bd69;" if error else "color:#77e4b1;")
        self.window.statusBar().showMessage(text,10000)
        if notify and hasattr(self.window,"tray_controller") and not self.window.isVisible():
            self.window.tray_controller.notify(text)

    def refresh_summary(self):
        if not self.session:self.resume_info.setText(tr("Última configuración: sin guardar."))
        else:
            ids=self.session.identities
            good=bool(all(ids) and len(set(ids))==2)
            self.resume_info.setText(tr("Última configuración: guardada · ")+(tr("identidades físicas distintas guardadas") if good else tr("identidad física no verificable; selección manual requerida"))+".")
        self.save.setEnabled(not self.window.demo)

    def apply_preferences(self):
        values={k:cb.isChecked() for k,cb in self.checks.items()}
        if os.name!="nt":values["autostart"]=False
        if not values["restore"]:values["auto_output"]=False
        new=Preferences(**values)
        if new.auto_output and not self.prefs.auto_output:
            confirm=Q.QMessageBox.question(self,tr("Activación automática"),tr("La aplicación podrá adquirir vJoy 1 y 2 y emitir señales al iniciar.\nSolo se activará si las dos identidades guardadas coinciden de forma única.\nComprueba izquierda/derecha y el perfil antes de guardar.\n¿Habilitar?"))
            if confirm!=Q.QMessageBox.StandardButton.Yes:
                self.checks["auto_output"].setChecked(False);new.auto_output=False
        try:
            new.save(self.pref_path)
        except (OSError,ValueError) as e:self.message(tr("No se pudieron guardar preferencias: ")+str(e),True);return
        try:
            set_startup(new.autostart)
        except OSError as e:
            new.autostart=False
            try:new.autostart=registered_startup();new.save(self.pref_path)
            except (OSError,ValueError):pass
            self.checks["autostart"].setChecked(new.autostart)
            self.prefs=new;self.message(tr("Preferencias locales guardadas; no se pudo actualizar inicio de Windows: ")+str(e),True);return
        self.prefs=new
        self.checks["auto_output"].setChecked(new.auto_output)
        if not self.prefs.restore:self.cancel_pending()
        elif not self.prefs.auto_output:self.auto_pending=False
        self.save_current()
        self.message(tr("Preferencias guardadas. Los cambios de inicio se aplican en la próxima apertura."),False)

    def cancel_pending(self):
        self.restore_pending=False;self.auto_pending=False;self.auto_ids=None

    def user_changed(self,*_):
        if self.restoring or self.window.demo:return
        # Si el usuario intervino, no autoactivar al terminar una espera.
        self.cancel_pending()
        self.save_timer.start()

    def save_current(self,explicit=False):
        if self.window.demo:
            if explicit:self.message(tr("La simulación no guarda asignaciones de hardware real."),True)
            return False
        sources=[slot.source_state() for slot in self.window.correction.slots]
        if any(s is None for s in sources) or sources[0].snap.key==sources[1].snap.key:
            if explicit:self.message(tr("Selecciona ambos T.16000M distintos en Corrección / vJoy antes de guardar."),True)
            return False
        try:
            configs=self.window.correction.frozen if self.window.correction.feeder else [slot.config() for slot in self.window.correction.slots]
            for cfg,s in zip(configs,sources):cfg.validate(len(s.snap.axes))
            current=Session(configs,[s.snap.identity for s in sources],self.window.correction.dll_path)
            if current!=self.session or explicit:
                current.save(self.session_path);self.session=current
            self.refresh_summary()
            if explicit:self.message(tr("Configuración de inicio guardada. ")+(tr("Ambas identidades disponibles.") if all(current.identities) and len(set(current.identities))==2 else tr("Identidades no verificables; deberás elegir los orígenes.")),False)
            return True
        except (ValueError,OSError,TypeError) as e:
            self.message(tr("No se guardó la última configuración: ")+str(e),True)
            return False

    def output_activated(self):
        self.cancel_pending();self.save_current()

    def tick(self):
        self.save.setEnabled(not self.window.demo)
        if self.window.demo:
            self.cancel_pending();return
        now=time.monotonic()
        if self.restore_pending:
            matched=resolve_sources(self.session.identities,self.window.states) if self.session else None
            if matched is None:
                if now>=self.deadline:
                    self.cancel_pending();self.message(tr("Perfil cargado, pero los orígenes no pudieron verificarse. Selección manual requerida; salida desactivada."),True,True)
                return
            self.restoring=True
            try:
                for slot,k in zip(self.window.correction.slots,matched):
                    slot.device.blockSignals(True)
                    try:
                        index=slot.device.findData(k)
                        if index<0:return
                        slot.device.setCurrentIndex(index)
                    finally:slot.device.blockSignals(False)
            finally:self.restoring=False
            self.restore_pending=False
            self.auto_ids=matched;self.auto_at=now+1.0
            self.message(tr("Perfil y orígenes físicos restaurados.")+(tr(" Activando vJoy…") if self.auto_pending else tr(" Salida virtual en vista previa.")))
        if self.auto_pending and self.auto_ids and now>=self.auto_at:
            expected=resolve_sources(self.session.identities,self.window.states)
            self.auto_pending=False
            if expected!=self.auto_ids or tuple(s.selected() for s in self.window.correction.slots)!=expected or self.window.diagnostic:
                self.message(tr("Cambió la asignación o hay un diagnóstico en curso. Activa la salida manualmente."),True,True);return
            ok=self.window.correction.activate(automatic=True)
            if ok:self.message(tr("Salida virtual activada automáticamente."),False,True)
            else:self.message(tr("No se pudo activar vJoy al inicio. Revisa el estado en Corrección / vJoy y activa manualmente."),True,True)

    def may_auto_activate(self,ids):
        return bool(self.prefs.restore and self.prefs.auto_output and self.session and self.auto_ids==tuple(ids)
                    and resolve_sources(self.session.identities,self.window.states)==tuple(ids))
