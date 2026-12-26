"""UI strings are translated at display time; saved axis roles remain stable."""
import json
from pathlib import Path
import os
import tempfile

LANGUAGES = {"es": "Español", "en": "English"}
_language = "es"

def set_language(language):
    global _language
    if language not in LANGUAGES:
        raise ValueError("Unsupported language")
    _language = language

def get_language():
    return _language

def tr(message, *args):
    text = EN.get(message, message) if _language == "en" else message
    return text.format(*args) if args else text

def translated_status(status):
    return " · ".join(tr(part) for part in status.split(" · "))

def load_language(root):
    try:
        path = Path(root) / "language.json"
        if path.stat().st_size > 1024:
            return "es"
        value = json.loads(path.read_text(encoding="utf-8"))
        lang = value.get("language") if isinstance(value, dict) else None
        return lang if lang in LANGUAGES else "es"
    except (OSError, ValueError, TypeError):
        return "es"

def save_language(root, language):
    if language not in LANGUAGES:
        raise ValueError("Unsupported language")
    root = Path(root)
    root.mkdir(parents=True, exist_ok=True)
    tmp = None
    try:
        with tempfile.NamedTemporaryFile("w", dir=root, encoding="utf-8", delete=False) as f:
            tmp = f.name
            json.dump({"language":language}, f)
        os.replace(tmp, root / "language.json")
    finally:
        if tmp and os.path.exists(tmp):
            os.unlink(tmp)

EN = {'\nPuedes activar el modo simulación.': '\nYou can enable simulation mode.',
 ' Activando vJoy…': ' Enabling vJoy…',
 ' Salida virtual en vista previa.': ' Virtual output in preview.',
 ' · SIMULADO': ' · SIMULATED',
 '. Comprueba joy.cpl.': '. Check joy.cpl.',
 '1 = lineal, > 1 = suave cerca del centro, < 1 = más sensible.': '1 = linear, > 1 = smoother near center, < 1 = more sensitive.',
 '1/3 · Reposo · {0} s': '1/3 · Rest · {0} s',
 '10 segundos': '10 seconds',
 '2/3 · Recorrido · {0} s': '2/3 · Full travel · {0} s',
 '3/3 · Retorno {0}/3 · {1} s': '3/3 · Return {0}/3 · {1} s',
 '30 segundos': '30 seconds',
 '43 s: reposo, recorrido completo y 3 retornos al centro.': '43 s: rest, full travel and 3 returns to center.',
 '43 s: reposo, recorrido completo y 3 retornos al centro. Confirma las funciones de los ejes antes de iniciar.': '43 s: rest, full travel '
                                                                                                                  'and 3 returns to '
                                                                                                                  'center. Confirm axis '
                                                                                                                  'roles before starting.',
 '60 segundos': '60 seconds',
 'Abrir StickTuner': 'Open StickTuner',
 'Activación automática': 'Automatic activation',
 'Activar salida vJoy': 'Enable vJoy output',
 'Activar salida virtual': 'Enable virtual output',
 'Activar salida virtual automáticamente': 'Enable virtual output automatically',
 'Ambas identidades disponibles.': 'Both identities available.',
 'Archivo de configuración demasiado grande.': 'Configuration file is too large.',
 'Asigna X e Y': 'Map X and Y',
 'Asigna X, Y, Giro y Deslizante exactamente una vez en Monitor.': 'Assign X, Y, Twist and Slider exactly once in Monitor.',
 'Asigna cuatro ejes SDL distintos.': 'Assign four different SDL axes.',
 'Asigna exactamente un eje X y uno Y en {0}.': 'Assign exactly one X and one Y axis on {0}.',
 'Asignación copiada; se reiniciaron correcciones de ejes reasignados.': 'Mapping copied; corrections for remapped axes were reset.',
 'Asignación de ejes modificada; repite el diagnóstico antes de aplicar sugerencias.': 'Axis mapping changed; repeat the diagnostic before '
                                                                                       'applying suggestions.',
 'Aún no existe una configuración de inicio; selecciona ambas palancas y guarda.': 'No startup configuration yet; select both sticks and '
                                                                                   'save.',
 'Botones activos': 'Active buttons',
 'Buscando dispositivos…': 'Looking for devices…',
 'CSV guardado: ': 'CSV saved: ',
 'Cambio de modo.': 'Mode changed.',
 'Cambió la asignación o hay un diagnóstico en curso. Activa la salida manualmente.': 'Mapping changed or a diagnostic is running. Enable '
                                                                                      'output manually.',
 'Cambió la conexión USB. Vuelve a iniciar la prueba.': 'USB connection changed. Restart the test.',
 'Cancelar': 'Cancel',
 'Cantidad de ejes inválida.': 'Invalid axis count.',
 'Cargar perfil': 'Load profile',
 'Cargar perfil JSON': 'Load JSON profile',
 'Centrar X/Y/giro': 'Center X/Y/twist',
 'Centro': 'Center',
 'Cierre completo de StickTuner.': 'StickTuner closed completely.',
 'Conecta tus joysticks USB.': 'Connect your USB joysticks.',
 'Conecta tus joysticks USB. Si ya están conectados, verifica joy.cpl en Windows.': 'Connect your USB joysticks. If already connected, '
                                                                                    'check joy.cpl in Windows.',
 'Configura el comportamiento de StickTuner al iniciar sesión en Windows y cuando cierras su ventana.': 'Configure what StickTuner does '
                                                                                                        'when you sign in to Windows and '
                                                                                                        'close its window.',
 'Configura vJoy 1 y 2: X, Y, Rz, Slider; 16 botones; 1 POV continuo. La salida exige hardware real.': 'Configure vJoy 1 and 2: X, Y, Rz, '
                                                                                                       'Slider; 16 buttons; 1 continuous '
                                                                                                       'POV. Output requires real '
                                                                                                       'hardware.',
 'Configuración de inicio guardada. ': 'Startup configuration saved. ',
 'Confirma que las funciones de ejes corresponden a tus palancas.\nAl iniciar, deja ambos joysticks en reposo durante 10 segundos. Después sigue las instrucciones en pantalla.\n\n¿Comenzar?': 'Confirm '
                                                                                                                                                                                                'axis '
                                                                                                                                                                                                'roles '
                                                                                                                                                                                                'match '
                                                                                                                                                                                                'your '
                                                                                                                                                                                                'sticks.\n'
                                                                                                                                                                                                'At '
                                                                                                                                                                                                'the '
                                                                                                                                                                                                'start, '
                                                                                                                                                                                                'leave '
                                                                                                                                                                                                'both '
                                                                                                                                                                                                'joysticks '
                                                                                                                                                                                                'at '
                                                                                                                                                                                                'rest '
                                                                                                                                                                                                'for '
                                                                                                                                                                                                '10 '
                                                                                                                                                                                                'seconds. '
                                                                                                                                                                                                'Then '
                                                                                                                                                                                                'follow '
                                                                                                                                                                                                'the '
                                                                                                                                                                                                'on-screen '
                                                                                                                                                                                                'instructions.\n'
                                                                                                                                                                                                '\n'
                                                                                                                                                                                                'Start?',
 'Copiar DZ diagnóstico': 'Copy diagnostic DZ',
 'Copiar ejes de Monitor': 'Copy Monitor axes',
 'Corrección / vJoy': 'Correction / vJoy',
 'Curva': 'Curve',
 'DLL seleccionada: ': 'Selected DLL: ',
 'DZ física copiada como punto de partida conservador; ajusta tras centrar.': 'Physical DZ copied as a conservative starting point; adjust '
                                                                              'after centering.',
 'DZ sugerida': 'Suggested DZ',
 'DZ visual': 'Display DZ',
 'DZ visual: umbral de comparación por eje, no aplicado al dispositivo.': 'Display DZ: per-axis comparison threshold, not applied to the '
                                                                          'device.',
 'Datos insuficientes': 'Insufficient data',
 'Dentro': 'Inside',
 'Derecho': 'Right',
 'Deriva': 'Drift',
 'Deslizante (sin centro)': 'Slider (uncentered)',
 'Desviación radial': 'Radial offset',
 'Detener salida': 'Stop output',
 'Detener salida virtual': 'Stop virtual output',
 'Diagnóstico': 'Diagnostic',
 'Diagnóstico cancelado por cierre de ventana.': 'Diagnostic canceled because the window was closed.',
 'Diagnóstico cancelado.': 'Diagnostic canceled.',
 'Diagnóstico de centrado': 'Centering diagnostic',
 'Diagnóstico de drift y jitter · Ajuste de ejes · Corrección virtual opcional': 'Drift and jitter diagnostics · Axis tuning · Optional '
                                                                                 'virtual correction',
 'Diagnóstico finalizado': 'Diagnostic complete',
 'Diagnóstico insuficiente o DZ superior a 50%. Revisa y repite.': 'Insufficient diagnostic data or DZ above 50%. Check and repeat.',
 'Dispositivo': 'Device',
 'Dispositivo vJoy {0} no disponible: habilítalo y cierra otros feeders.': 'vJoy device {0} unavailable: enable it and close other '
                                                                           'feeders.',
 'Eje': 'Axis',
 'Eje (%)': 'Axis (%)',
 'Eje SDL': 'SDL axis',
 'Eje de perfil inválido.': 'Invalid profile axis.',
 'Eje vJoy': 'vJoy axis',
 'Eje {0}': 'Axis {0}',
 'El eje no fue diagnosticado como centrado.': 'The axis was not diagnosed as centered.',
 'El inicio automático solo está disponible en Windows.': 'Automatic startup is only available on Windows.',
 'El inicio automático y la activación automática no se transfieren. Desactiva el inicio de HOSAS Monitor y vuelve a habilitar estas opciones en StickTuner tras probarlo.': 'Automatic '
                                                                                                                                                                             'startup '
                                                                                                                                                                             'and '
                                                                                                                                                                             'activation '
                                                                                                                                                                             'are '
                                                                                                                                                                             'not '
                                                                                                                                                                             'transferred. '
                                                                                                                                                                             'Disable '
                                                                                                                                                                             'HOSAS '
                                                                                                                                                                             'Monitor '
                                                                                                                                                                             'startup '
                                                                                                                                                                             'and '
                                                                                                                                                                             're-enable '
                                                                                                                                                                             'these '
                                                                                                                                                                             'options '
                                                                                                                                                                             'in '
                                                                                                                                                                             'StickTuner '
                                                                                                                                                                             'after '
                                                                                                                                                                             'testing.',
 'Elegir DLL x64': 'Choose x64 DLL',
 'Entrada': 'Input',
 'Error SDL: ': 'SDL error: ',
 'Error de lectura SDL; salida detenida.': 'SDL read error; output stopped.',
 'Error de lectura; diagnóstico cancelado.': 'Read error; diagnostic canceled.',
 'Error leyendo SDL: ': 'Error reading SDL: ',
 'Escala XY': 'XY scale',
 'Estable en prueba': 'Stable in test',
 'Estado': 'Status',
 'Evaluación': 'Assessment',
 'Exportar diagnóstico CSV': 'Export diagnostic CSV',
 'Exportar historial CSV': 'Export history CSV',
 'Formato de perfil no compatible.': 'Incompatible profile format.',
 'Fuera': 'Outside',
 'Función': 'Role',
 'Función / centro': 'Role / center',
 'Físico': 'Physical',
 'Ganancia': 'Gain',
 'Giro': 'Twist',
 'Giro (centrado)': 'Twist (centered)',
 'Guardar CSV': 'Save CSV',
 'Guardar configuración de inicio ahora': 'Save startup configuration now',
 'Guardar perfil JSON': 'Save JSON profile',
 'Guardar perfil de ambos joysticks': 'Save profile for both joysticks',
 'Guardar preferencias': 'Save preferences',
 'HOSAS Monitor conserva una entrada de inicio con Windows. Desactívala en la aplicación anterior antes de habilitar la de StickTuner. No ejecutes ambos a la vez.': 'HOSAS '
                                                                                                                                                                     'Monitor '
                                                                                                                                                                     'still '
                                                                                                                                                                     'has '
                                                                                                                                                                     'a '
                                                                                                                                                                     'Windows '
                                                                                                                                                                     'startup '
                                                                                                                                                                     'entry. '
                                                                                                                                                                     'Disable '
                                                                                                                                                                     'it '
                                                                                                                                                                     'in '
                                                                                                                                                                     'the '
                                                                                                                                                                     'old '
                                                                                                                                                                     'app '
                                                                                                                                                                     'before '
                                                                                                                                                                     'enabling '
                                                                                                                                                                     'StickTuner '
                                                                                                                                                                     'startup. '
                                                                                                                                                                     'Do '
                                                                                                                                                                     'not '
                                                                                                                                                                     'run '
                                                                                                                                                                     'both '
                                                                                                                                                                     'at '
                                                                                                                                                                     'once.',
 'Historial en vivo': 'Live history',
 'Identidad de joystick inválida.': 'Invalid joystick identity.',
 'Identidades no verificables; deberás elegir los orígenes.': 'Identities not verifiable; select sources manually.',
 'Idioma / Language': 'Language / Idioma',
 'Idioma guardado. Sal completamente de StickTuner y vuelve a abrirlo para aplicar el cambio. La salida virtual no se detiene automáticamente.': 'Language '
                                                                                                                                                 'saved. '
                                                                                                                                                 'Exit '
                                                                                                                                                 'StickTuner '
                                                                                                                                                 'completely '
                                                                                                                                                 'and '
                                                                                                                                                 'reopen '
                                                                                                                                                 'it '
                                                                                                                                                 'to '
                                                                                                                                                 'apply '
                                                                                                                                                 'the '
                                                                                                                                                 'change. '
                                                                                                                                                 'Virtual '
                                                                                                                                                 'output '
                                                                                                                                                 'is '
                                                                                                                                                 'not '
                                                                                                                                                 'stopped '
                                                                                                                                                 'automatically.',
 'Ignorar': 'Ignore',
 'Inicia al entrar en tu cuenta de Windows; no requiere una tarea ni servicio elevado.': 'Starts when you sign in to Windows; no elevated '
                                                                                         'task or service required.',
 'Iniciar con Windows': 'Start with Windows',
 'Iniciar diagnóstico': 'Start diagnostic',
 'Iniciar en la bandeja con Windows': 'Start in system tray with Windows',
 'Inicio Windows: ': 'Windows startup: ',
 'Inicio automático de Windows.': 'Windows automatic startup.',
 'Inicio y bandeja': 'Startup & tray',
 'Inicio y bandeja del sistema': 'Startup and system tray',
 'Inversión inválida.': 'Invalid inversion.',
 'Invertir': 'Invert',
 'Izquierdo': 'Left',
 'Jitter': 'Jitter',
 'Jitter P95−P05': 'Jitter P95−P05',
 'La aplicación podrá adquirir vJoy 1 y 2 y emitir señales al iniciar.\nSolo se activará si las dos identidades guardadas coinciden de forma única.\nComprueba izquierda/derecha y el perfil antes de guardar.\n¿Habilitar?': 'The '
                                                                                                                                                                                                                              'app '
                                                                                                                                                                                                                              'may '
                                                                                                                                                                                                                              'acquire '
                                                                                                                                                                                                                              'vJoy '
                                                                                                                                                                                                                              '1 '
                                                                                                                                                                                                                              'and '
                                                                                                                                                                                                                              '2 '
                                                                                                                                                                                                                              'and '
                                                                                                                                                                                                                              'send '
                                                                                                                                                                                                                              'signals '
                                                                                                                                                                                                                              'on '
                                                                                                                                                                                                                              'startup.\n'
                                                                                                                                                                                                                              'It '
                                                                                                                                                                                                                              'will '
                                                                                                                                                                                                                              'activate '
                                                                                                                                                                                                                              'only '
                                                                                                                                                                                                                              'if '
                                                                                                                                                                                                                              'both '
                                                                                                                                                                                                                              'saved '
                                                                                                                                                                                                                              'identities '
                                                                                                                                                                                                                              'match '
                                                                                                                                                                                                                              'uniquely.\n'
                                                                                                                                                                                                                              'Check '
                                                                                                                                                                                                                              'left/right '
                                                                                                                                                                                                                              'and '
                                                                                                                                                                                                                              'the '
                                                                                                                                                                                                                              'profile '
                                                                                                                                                                                                                              'before '
                                                                                                                                                                                                                              'saving.\n'
                                                                                                                                                                                                                              'Enable?',
 'La aplicación sigue funcionando. Para salir, usa el menú del icono de la bandeja.': 'The app is still running. To quit, use the tray '
                                                                                      'icon menu.',
 'La asignación contiene ejes no disponibles.': 'Mapping contains unavailable axes.',
 'La identidad de los dos orígenes no permite activación automática.': 'The identity of the two sources does not allow automatic '
                                                                       'activation.',
 'La salida requiere Windows x64 y Python/EXE de 64 bits.': 'Output requires Windows x64 and 64-bit Python/EXE.',
 'La salida se calcula aunque vJoy esté desactivado. Curva 1 = lineal; >1 suaviza el centro; <1 aumenta sensibilidad. Ganancia 100% = normal. Slider se procesa sin centrado ni DZ. Los perfiles no vinculan automáticamente dos dispositivos idénticos.': 'Output '
                                                                                                                                                                                                                                                           'is '
                                                                                                                                                                                                                                                           'calculated '
                                                                                                                                                                                                                                                           'even '
                                                                                                                                                                                                                                                           'when '
                                                                                                                                                                                                                                                           'vJoy '
                                                                                                                                                                                                                                                           'is '
                                                                                                                                                                                                                                                           'disabled. '
                                                                                                                                                                                                                                                           'Curve '
                                                                                                                                                                                                                                                           '1 '
                                                                                                                                                                                                                                                           '= '
                                                                                                                                                                                                                                                           'linear; '
                                                                                                                                                                                                                                                           '>1 '
                                                                                                                                                                                                                                                           'softens '
                                                                                                                                                                                                                                                           'center; '
                                                                                                                                                                                                                                                           '<1 '
                                                                                                                                                                                                                                                           'increases '
                                                                                                                                                                                                                                                           'sensitivity. '
                                                                                                                                                                                                                                                           'Gain '
                                                                                                                                                                                                                                                           '100% '
                                                                                                                                                                                                                                                           '= '
                                                                                                                                                                                                                                                           'normal. '
                                                                                                                                                                                                                                                           'Slider '
                                                                                                                                                                                                                                                           'is '
                                                                                                                                                                                                                                                           'processed '
                                                                                                                                                                                                                                                           'without '
                                                                                                                                                                                                                                                           'centering '
                                                                                                                                                                                                                                                           'or '
                                                                                                                                                                                                                                                           'DZ. '
                                                                                                                                                                                                                                                           'Profiles '
                                                                                                                                                                                                                                                           'do '
                                                                                                                                                                                                                                                           'not '
                                                                                                                                                                                                                                                           'automatically '
                                                                                                                                                                                                                                                           'pair '
                                                                                                                                                                                                                                                           'identical '
                                                                                                                                                                                                                                                           'devices.',
 'La salida vJoy sigue funcionando. Usa Salir completamente en el menú de la bandeja para detenerla.': 'vJoy output continues running. Use '
                                                                                                       'Exit completely in the tray menu '
                                                                                                       'to stop it.',
 'La simulación no guarda asignaciones de hardware real.': 'Simulation does not save real hardware mappings.',
 'Lectura': 'Reading',
 'Lecturas en % del recorrido por semieje. Centro = mediana del reposo. Jitter = P95−P05. Retorno = peor mediana de los 3 ciclos. DZ = pico absoluto observado + 0,5 puntos porcentuales, redondeado hacia arriba. Umbrales heurísticos: deriva ≥ 0,5%, jitter ≥ 0,5%, retorno ≥ 1%. Si DZ ≥ 10% o recorrido incompleto, revisa asignación y repite la prueba. No es una calibración ni certificación del hardware.': 'Readings '
                                                                                                                                                                                                                                                                                                                                                                                                                      'are '
                                                                                                                                                                                                                                                                                                                                                                                                                      'percentages '
                                                                                                                                                                                                                                                                                                                                                                                                                      'of '
                                                                                                                                                                                                                                                                                                                                                                                                                      'half-axis '
                                                                                                                                                                                                                                                                                                                                                                                                                      'travel. '
                                                                                                                                                                                                                                                                                                                                                                                                                      'Center '
                                                                                                                                                                                                                                                                                                                                                                                                                      '= '
                                                                                                                                                                                                                                                                                                                                                                                                                      'resting '
                                                                                                                                                                                                                                                                                                                                                                                                                      'median. '
                                                                                                                                                                                                                                                                                                                                                                                                                      'Jitter '
                                                                                                                                                                                                                                                                                                                                                                                                                      '= '
                                                                                                                                                                                                                                                                                                                                                                                                                      'P95−P05. '
                                                                                                                                                                                                                                                                                                                                                                                                                      'Return '
                                                                                                                                                                                                                                                                                                                                                                                                                      '= '
                                                                                                                                                                                                                                                                                                                                                                                                                      'worst '
                                                                                                                                                                                                                                                                                                                                                                                                                      'median '
                                                                                                                                                                                                                                                                                                                                                                                                                      'of '
                                                                                                                                                                                                                                                                                                                                                                                                                      'the '
                                                                                                                                                                                                                                                                                                                                                                                                                      'three '
                                                                                                                                                                                                                                                                                                                                                                                                                      'cycles. '
                                                                                                                                                                                                                                                                                                                                                                                                                      'DZ '
                                                                                                                                                                                                                                                                                                                                                                                                                      '= '
                                                                                                                                                                                                                                                                                                                                                                                                                      'observed '
                                                                                                                                                                                                                                                                                                                                                                                                                      'absolute '
                                                                                                                                                                                                                                                                                                                                                                                                                      'peak '
                                                                                                                                                                                                                                                                                                                                                                                                                      '+ '
                                                                                                                                                                                                                                                                                                                                                                                                                      '0.5 '
                                                                                                                                                                                                                                                                                                                                                                                                                      'percentage '
                                                                                                                                                                                                                                                                                                                                                                                                                      'points, '
                                                                                                                                                                                                                                                                                                                                                                                                                      'rounded '
                                                                                                                                                                                                                                                                                                                                                                                                                      'up. '
                                                                                                                                                                                                                                                                                                                                                                                                                      'Heuristic '
                                                                                                                                                                                                                                                                                                                                                                                                                      'thresholds: '
                                                                                                                                                                                                                                                                                                                                                                                                                      'drift '
                                                                                                                                                                                                                                                                                                                                                                                                                      '≥ '
                                                                                                                                                                                                                                                                                                                                                                                                                      '0.5%, '
                                                                                                                                                                                                                                                                                                                                                                                                                      'jitter '
                                                                                                                                                                                                                                                                                                                                                                                                                      '≥ '
                                                                                                                                                                                                                                                                                                                                                                                                                      '0.5%, '
                                                                                                                                                                                                                                                                                                                                                                                                                      'return '
                                                                                                                                                                                                                                                                                                                                                                                                                      '≥ '
                                                                                                                                                                                                                                                                                                                                                                                                                      '1%. '
                                                                                                                                                                                                                                                                                                                                                                                                                      'If '
                                                                                                                                                                                                                                                                                                                                                                                                                      'DZ '
                                                                                                                                                                                                                                                                                                                                                                                                                      '≥ '
                                                                                                                                                                                                                                                                                                                                                                                                                      '10% '
                                                                                                                                                                                                                                                                                                                                                                                                                      'or '
                                                                                                                                                                                                                                                                                                                                                                                                                      'travel '
                                                                                                                                                                                                                                                                                                                                                                                                                      'is '
                                                                                                                                                                                                                                                                                                                                                                                                                      'incomplete, '
                                                                                                                                                                                                                                                                                                                                                                                                                      'check '
                                                                                                                                                                                                                                                                                                                                                                                                                      'the '
                                                                                                                                                                                                                                                                                                                                                                                                                      'mapping '
                                                                                                                                                                                                                                                                                                                                                                                                                      'and '
                                                                                                                                                                                                                                                                                                                                                                                                                      'repeat '
                                                                                                                                                                                                                                                                                                                                                                                                                      'the '
                                                                                                                                                                                                                                                                                                                                                                                                                      'test. '
                                                                                                                                                                                                                                                                                                                                                                                                                      'This '
                                                                                                                                                                                                                                                                                                                                                                                                                      'is '
                                                                                                                                                                                                                                                                                                                                                                                                                      'not '
                                                                                                                                                                                                                                                                                                                                                                                                                      'hardware '
                                                                                                                                                                                                                                                                                                                                                                                                                      'calibration '
                                                                                                                                                                                                                                                                                                                                                                                                                      'or '
                                                                                                                                                                                                                                                                                                                                                                                                                      'certification.',
 'Los perfiles JSON de la versión anterior siguen siendo compatibles. Los ajustes de inicio se guardan localmente en ': 'JSON profiles '
                                                                                                                        'from the previous '
                                                                                                                        'version remain '
                                                                                                                        'compatible. '
                                                                                                                        'Startup settings '
                                                                                                                        'are saved locally '
                                                                                                                        'in ',
 'Minimizar a la bandeja al cerrar con X': 'Minimize to tray when closing with X',
 'Modo cambiado; diagnóstico cancelado.': 'Mode changed; diagnostic canceled.',
 'Modo simulación': 'Simulation mode',
 'Monitor': 'Monitor',
 'Monitor físico de solo lectura · salida virtual desactivada por defecto': 'Read-only physical monitor · virtual output disabled by '
                                                                            'default',
 'Movimiento': 'Movement',
 'Muestras inválidas.': 'Invalid samples.',
 'Mueve X, Y, giro y slider de ambos joysticks lentamente a todos sus extremos.': 'Slowly move X, Y, twist and slider on both joysticks '
                                                                                  'through their full travel.',
 'Mueve y suelta ambas palancas antes de los últimos 2 segundos.': 'Move and release both sticks before the last 2 seconds.',
 'Máx.': 'Max.',
 'Mín.': 'Min.',
 'Ninguno': 'None',
 'No': 'No',
 'No se encontró vJoyInterface.dll x64. Instala vJoy y elige el DLL instalado.': 'x64 vJoyInterface.dll not found. Install vJoy and select '
                                                                                 'the installed DLL.',
 'No se guardaron datos de esta prueba.': 'No data was saved for this test.',
 'No se guardaron las preferencias nuevas: ': 'New preferences were not saved: ',
 'No se guardó la última configuración: ': 'Last configuration was not saved: ',
 'No se importaron las preferencias anteriores: ': 'Previous preferences were not imported: ',
 'No se importó la última sesión anterior: ': 'Previous session was not imported: ',
 'No se pudieron guardar preferencias: ': 'Could not save preferences: ',
 'No se pudo activar vJoy al inicio. Revisa el estado en Corrección / vJoy y activa manualmente.': 'Could not enable vJoy on startup. '
                                                                                                   'Check Correction / vJoy and enable '
                                                                                                   'manually.',
 'No se pudo adquirir vJoy {0}.': 'Could not acquire vJoy {0}.',
 'No se pudo cargar SDK x64: {0}': 'Could not load x64 SDK: {0}',
 'No se pudo escribir POV vJoy {0}.': 'Could not write vJoy {0} POV.',
 'No se pudo escribir botón vJoy {0}.': 'Could not write vJoy {0} button.',
 'No se pudo escribir eje vJoy {0}.': 'Could not write vJoy {0} axis.',
 'No se pudo guardar CSV: ': 'Could not save CSV: ',
 'No se pudo guardar idioma: ': 'Could not save language: ',
 'No se pudo iniciar SDL: ': 'Could not initialize SDL: ',
 'No se pudo preparar la sesión local: ': 'Could not prepare the local session: ',
 'No se pudo reiniciar vJoy {0}.': 'Could not reset vJoy {0}.',
 'Nombre de sesión; mueve una palanca para identificarla y escribe Izquierdo o Derecho.': 'Session name: move one stick to identify it and '
                                                                                          'enter Left or Right.',
 'Oculta la ventana al inicio automático; conserva la aplicación y su salida en segundo plano.': 'Hides the window at automatic startup; '
                                                                                                 'keeps the app and output running in the '
                                                                                                 'background.',
 'Origen físico': 'Physical source',
 'Otro (centrado)': 'Other (centered)',
 'POSICIÓN X / Y': 'X / Y POSITION',
 'Palanca en movimiento o demasiado lejos del centro. Suelta y repite.': 'Stick moving or too far from center. Release and repeat.',
 'Perfil JSON (*.json)': 'JSON profile (*.json)',
 'Perfil anterior cargado. Esperando identificar ambas palancas…': 'Previous profile loaded. Waiting to identify both sticks…',
 'Perfil anterior cargado; identidad no verificable. Selecciona las dos palancas y activa manualmente.': 'Previous profile loaded; '
                                                                                                         'identity not verifiable. Select '
                                                                                                         'both sticks and enable output '
                                                                                                         'manually.',
 'Perfil cargado, pero los orígenes no pudieron verificarse. Selección manual requerida; salida desactivada.': 'Profile loaded, but '
                                                                                                               'sources could not be '
                                                                                                               'verified. Manual selection '
                                                                                                               'required; output disabled.',
 'Perfil cargado. Selecciona manualmente las palancas correctas antes de activar.': 'Profile loaded. Manually select the correct sticks '
                                                                                    'before enabling output.',
 'Perfil demasiado grande.': 'Profile is too large.',
 'Perfil guardado: ': 'Profile saved: ',
 'Perfil incompleto.': 'Incomplete profile.',
 'Perfil y orígenes físicos restaurados.': 'Profile and physical sources restored.',
 'Pico absoluto': 'Absolute peak',
 'Preferencia inválida: {0}.': 'Invalid preference: {0}.',
 'Preferencias guardadas. Los cambios de inicio se aplican en la próxima apertura.': 'Preferences saved. Startup changes apply on the next '
                                                                                     'launch.',
 'Preferencias locales guardadas; no se pudo actualizar inicio de Windows: ': 'Local preferences saved; could not update Windows startup: ',
 'Preferencias no compatibles.': 'Incompatible preferences.',
 'Preferencias: ': 'Preferences: ',
 'Primero ejecuta un diagnóstico de esta palanca.': 'Run a diagnostic on this stick first.',
 'QUIETO: registrando centro.': 'HOLD STILL: recording center.',
 'Recorrido incompleto': 'Incomplete travel',
 'Recupera los parámetros y, cuando las identidades coinciden, la asignación izquierda/derecha.': 'Restores settings and, when identities '
                                                                                                  'match, the left/right mapping.',
 'Reposo': 'Rest',
 'Requiere ambos T.16000M reconocidos de forma única y un perfil válido. No se activa en modo simulación.': 'Requires both T.16000M '
                                                                                                            'devices to be uniquely '
                                                                                                            'identified and a valid '
                                                                                                            'profile. Does not activate in '
                                                                                                            'simulation mode.',
 'Restablecer': 'Reset',
 'Restaurar última configuración': 'Restore last configuration',
 'Resultado de la prueba': 'Test results',
 'Retorno': 'Return',
 'Revisa los resultados y exporta el informe si lo necesitas.': 'Review the results and export the report if needed.',
 'Revisar prueba': 'Review test',
 'Ruta SDK inválida.': 'Invalid SDK path.',
 'SDK y driver no coinciden ({0:#x} / {1:#x}).': 'SDK and driver do not match ({0:#x} / {1:#x}).',
 'SDL no disponible': 'SDL unavailable',
 'SIMULACIÓN · ': 'SIMULATION · ',
 'Salida': 'Output',
 'Salida activa. Configura tus juegos y herramientas de asignación de controles con los vJoy, no los dispositivos físicos. Si necesitas ocultar los físicos, utiliza HidHide por separado.': 'Output '
                                                                                                                                                                                             'active. '
                                                                                                                                                                                             'Configure '
                                                                                                                                                                                             'your '
                                                                                                                                                                                             'games '
                                                                                                                                                                                             'and '
                                                                                                                                                                                             'input '
                                                                                                                                                                                             'mapping '
                                                                                                                                                                                             'tools '
                                                                                                                                                                                             'to '
                                                                                                                                                                                             'use '
                                                                                                                                                                                             'vJoy, '
                                                                                                                                                                                             'not '
                                                                                                                                                                                             'the '
                                                                                                                                                                                             'physical '
                                                                                                                                                                                             'devices. '
                                                                                                                                                                                             'If '
                                                                                                                                                                                             'physical '
                                                                                                                                                                                             'devices '
                                                                                                                                                                                             'need '
                                                                                                                                                                                             'hiding, '
                                                                                                                                                                                             'use '
                                                                                                                                                                                             'HidHide '
                                                                                                                                                                                             'separately.',
 'Salida detenida desde la bandeja.': 'Output stopped from the system tray.',
 'Salida detenida por el usuario.': 'Output stopped by user.',
 'Salida detenida: ': 'Output stopped: ',
 'Salida virtual activada automáticamente.': 'Virtual output enabled automatically.',
 'Salida ya activa.': 'Output is already active.',
 'Salir completamente': 'Exit completely',
 'Se desconectó o cambió un origen físico. No se reconectará automáticamente.': 'A physical source was disconnected or changed. It will '
                                                                                'not reconnect automatically.',
 'Se emitirán ejes, botones y POV hacia vJoy 1 y 2.\nConfirma las palancas izquierda/derecha y sus ejes.\nCierra el juego o deja el simulador en un estado seguro para la configuración.\n¿Activar?': 'Axes, '
                                                                                                                                                                                                      'buttons '
                                                                                                                                                                                                      'and '
                                                                                                                                                                                                      'POV '
                                                                                                                                                                                                      'will '
                                                                                                                                                                                                      'be '
                                                                                                                                                                                                      'sent '
                                                                                                                                                                                                      'to '
                                                                                                                                                                                                      'vJoy '
                                                                                                                                                                                                      '1 '
                                                                                                                                                                                                      'and '
                                                                                                                                                                                                      '2.\n'
                                                                                                                                                                                                      'Confirm '
                                                                                                                                                                                                      'left/right '
                                                                                                                                                                                                      'sticks '
                                                                                                                                                                                                      'and '
                                                                                                                                                                                                      'their '
                                                                                                                                                                                                      'axes.\n'
                                                                                                                                                                                                      'Close '
                                                                                                                                                                                                      'the '
                                                                                                                                                                                                      'game '
                                                                                                                                                                                                      'or '
                                                                                                                                                                                                      'put '
                                                                                                                                                                                                      'the '
                                                                                                                                                                                                      'simulator '
                                                                                                                                                                                                      'in '
                                                                                                                                                                                                      'a '
                                                                                                                                                                                                      'safe '
                                                                                                                                                                                                      'state '
                                                                                                                                                                                                      'for '
                                                                                                                                                                                                      'configuration.\n'
                                                                                                                                                                                                      'Enable?',
 'Se perdió el control de vJoy {0}.': 'Lost control of vJoy {0}.',
 'Se requieren al menos 20 muestras recientes. Espera con la palanca suelta.': 'At least 20 recent samples are required. Wait with the '
                                                                               'stick released.',
 'Se requieren cuatro ejes por joystick.': 'Four axes per joystick are required.',
 'Se requieren dos identificadores físicos.': 'Two physical identities are required.',
 'Se requieren dos perfiles.': 'Two profiles are required.',
 'Selecciona ambos T.16000M distintos en Corrección / vJoy antes de guardar.': 'Select two distinct T.16000M devices in Correction / vJoy '
                                                                               'before saving.',
 'Selecciona ambos T.16000M físicos.': 'Select both physical T.16000M joysticks.',
 'Selecciona dos IDs vJoy distintos.': 'Select two different vJoy IDs.',
 'Selecciona dos palancas físicas distintas.': 'Select two different physical joysticks.',
 'Selecciona un dispositivo. Identifica cada palanca en Monitor antes de conectar la salida.': 'Select a device. Identify each stick in '
                                                                                               'Monitor before connecting output.',
 'Selecciona un joystick conectado.': 'Select a connected joystick.',
 'Selecciona una palanca': 'Select a joystick',
 'Selecciona vJoyInterface.dll x64 del driver instalado.': 'Select x64 vJoyInterface.dll from the installed driver.',
 'Selecciona vJoyInterface.dll x64 instalado': 'Select installed x64 vJoyInterface.dll',
 'Sensibilidad': 'Sensitivity',
 'Sesión no compatible.': 'Incompatible session.',
 'Simula dos joysticks; no usa el hardware.': 'Simulate two joysticks without using hardware.',
 'Sin centro': 'Uncentered',
 'Sin centro / excluido': 'Uncentered / excluded',
 'Sin diagnóstico todavía.': 'No diagnostic yet.',
 'Sin origen seleccionado.': 'No source selected.',
 'Sin señal': 'No signal',
 'Slider: no admite centrado ni deadzone.': 'Slider: centering and deadzone are not supported.',
 'StickTuner iniciado en la bandeja.': 'StickTuner started in the system tray.',
 'StickTuner ya está abierto. Revisa el icono de la bandeja.': 'StickTuner is already open. Check the system tray icon.',
 'StickTuner · Salida vJoy activa': 'StickTuner · vJoy output active',
 'StickTuner · Vista previa': 'StickTuner · Preview',
 'Suelta ambas palancas completamente. No toques los ejes centrados.': 'Release both sticks completely. Do not touch the centered axes.',
 'Sí': 'Yes',
 'T.16000M simulado {0}': 'T.16000M simulated {0}',
 'Tiempo relativo (s)': 'Relative time (s)',
 'Todavía no hay muestras.': 'No samples yet.',
 'Umbral de visualización. No cambia la zona muerta real.': 'Display threshold only. Does not change the actual deadzone.',
 'Umbrales visuales actualizados. No se modificó el hardware ni el juego; para salida virtual usa pestaña Corrección.': 'Display '
                                                                                                                        'thresholds '
                                                                                                                        'updated. No '
                                                                                                                        'hardware or game '
                                                                                                                        'settings were '
                                                                                                                        'changed; use the '
                                                                                                                        'Correction tab '
                                                                                                                        'for virtual '
                                                                                                                        'output.',
 'Usar DZ solo en monitor': 'Apply DZ to monitor only',
 'Usar hardware real': 'Use real hardware',
 'Verificar vJoy 1 y 2': 'Verify vJoy 1 and 2',
 'X (centrado)': 'X (centered)',
 'X asignado (%)': 'Mapped X (%)',
 'Y (centrado)': 'Y (centered)',
 'Y asignado (%)': 'Mapped Y (%)',
 'identidad física no verificable; selección manual requerida': 'physical identity not verifiable; manual selection required',
 'identidades físicas distintas guardadas': 'distinct physical identities saved',
 'vJoy 1 y 2 disponibles, ejes/botones/POV verificados. No se emitieron señales.': 'vJoy 1 and 2 available, axes/buttons/POV verified. No '
                                                                                   'signals sent.',
 'vJoy no está habilitado en Windows.': 'vJoy is not enabled in Windows.',
 'vJoy {0}: activa X, Y, Rz y Slider en Configure vJoy.': 'vJoy {0}: enable X, Y, Rz and Slider in Configure vJoy.',
 'vJoy {0}: centro capturado. Slider sin cambios.': 'vJoy {0}: center captured. Slider unchanged.',
 'vJoy {0}: configura 16 botones y 1 POV continuo.': 'vJoy {0}: configure 16 buttons and 1 continuous POV.',
 'vJoy {0}: falló POV': 'vJoy {0}: POV failed',
 'vJoy {0}: falló liberar POV': 'vJoy {0}: failed to release POV',
 'vJoy {0}: falló liberar botones': 'vJoy {0}: failed to release buttons',
 'vJoy {0}: falló neutralización': 'vJoy {0}: neutralization failed',
 'vJoy {0}: falló reset': 'vJoy {0}: reset failed',
 'vJoy {0}: posesión perdida': 'vJoy {0}: ownership lost',
 '{0}  ·  ID SDL {1}': '{0}  ·  SDL ID {1}',
 '{0} dispositivo(s)': '{0} device(s)',
 '{0} · ID SDL {1} · Botones: {2} · POV: {3}': '{0} · SDL ID {1} · Buttons: {2} · POV: {3}',
 '{0}: valor inválido ({1} a {2}).': '{0}: invalid value ({1} to {2}).',
 'Índice de eje fuera de rango.': 'Axis index out of range.',
 'Índice del eje físico SDL (consulta Monitor).': 'Physical SDL axis index (see Monitor).',
 'Última configuración: guardada · ': 'Last configuration: saved · ',
 'Última configuración: sin guardar.': 'Last configuration: not saved.',
 'Última sesión de HOSAS Monitor importada. Verifica los lados y ejes antes de activar vJoy.': 'Previous HOSAS Monitor session imported. '
                                                                                               'Verify sides and axes before enabling '
                                                                                               'vJoy.',
 'Última sesión: ': 'Last session: ',
 '● CORRECCIÓN EN VISTA PREVIA': '● CORRECTION PREVIEW',
 '● Conectado': '● Connected',
 '● Desconectado': '● Disconnected',
 '● SALIDA VIRTUAL ACTIVA · vJoy 1 y 2': '● VIRTUAL OUTPUT ACTIVE · vJoy 1 and 2'}
