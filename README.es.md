# StickTuner · v2.2.0 (candidata)

[English](README.md) | Español
Aplicación local para Windows 11 escrita en Python 3.12, Pygame/SDL2, PySide6,
PyQtGraph y NumPy. Diseñada para dos Thrustmaster T.16000M, con soporte de otros
joysticks que SDL detecte.

## Migrar desde HOSAS Monitor

StickTuner v2.1.0 conserva el motor de HOSAS Monitor v2.1. Esta edición cambia
la identidad de la aplicación, el icono, la ruta de configuración y el EXE.
La aplicación anterior queda como respaldo.

1. En HOSAS Monitor guarda un perfil JSON de respaldo en Corrección / vJoy.
   Si utilizas v2.1, desmarca **Iniciar con Windows**, guarda preferencias y
   pulsa **Guardar configuración de inicio ahora**. Sal completamente desde
   la bandeja (la X no basta); no dejes ambos programas ejecutándose.
2. Extrae este ZIP a una carpeta independiente y ejecuta `generar_exe.bat`.
   Conserva toda la carpeta `dist\StickTuner` y ubícala en su ruta definitiva.
3. En HidHide, pestaña **Applications**, agrega la ruta completa del nuevo
   `StickTuner.exe`. Conserva la entrada anterior como respaldo. En **Devices**,
   conserva ocultos los joysticks físicos y visibles los dispositivos vJoy.
4. Ejecuta StickTuner en modo normal (no simulación). Si existen los archivos de
   HOSAS Monitor v2.1 y no hay configuración propia de StickTuner, importa los
   parámetros y las preferencias compatibles, incluida la última sesión y las
   identidades cuando estén disponibles. No modifica la carpeta de HOSAS Monitor.
   Si la migración no está disponible (p. ej. v2.0), carga tu perfil JSON anterior
   con **Cargar perfil JSON**. También puedes usar esa opción si ya tienes una
   sesión propia y deseas importar el respaldo manualmente.
5. Revisa los orígenes izquierdo/derecho y confirma los centros, las deadzones y
   el movimiento de los ejes, botones y POV. Activa vJoy manualmente y verifica
   ambos dispositivos en `joy.cpl`, tu herramienta de asignación y tu juego. Conserva los IDs de
   vJoy 1 y 2; no necesitas reinstalar sus controladores.
6. En **Inicio y bandeja**, guarda la configuración de inicio. La migración no
   habilita el inicio automático ni la activación automática de vJoy. Una vez
   conforme, activa las opciones que quieras, guarda preferencias y reinicia
   Windows para comprobar su funcionamiento. No habilites los dos programas al
   iniciar la sesión.
7. Cierra con X y comprueba que la salida sigue funcionando; desde el icono de
   StickTuner elige **Salir completamente** y verifica que se libera vJoy.

### Volver a la versión anterior
Deshabilita el inicio automático de StickTuner en **Inicio y bandeja**,
guarda preferencias y sal completamente. Vuelve a abrir HOSAS Monitor
y habilita allí las preferencias de inicio que utilizabas. Sus archivos
originales y su autorización de HidHide permanecen intactos.

## Inicio automático y bandeja (v2.1.0)

Nueva pestaña **Inicio y bandeja**:

- **Iniciar con Windows:** registra una entrada propia en HKCU
  `Software\Microsoft\Windows\CurrentVersion\Run`. Se ejecuta al iniciar la
  sesión de tu cuenta de Windows, sin administrador. Desactiva la casilla y
  guarda para borrar esa entrada. Si cambias la ubicación del EXE, vuelve a
  guardar preferencias para actualizar la ruta. Windows puede permitir
  deshabilitar aplicaciones de inicio desde su propia configuración.
- **Restaurar última configuración** (por defecto): recupera centros,
  asignaciones de ejes, deadzones, curvas, ganancia e inversión, además de
  la ruta SDK seleccionada. Se guarda localmente cuando modificas una
  configuración válida con ambos orígenes seleccionados, al activar la
  salida o cerrar la ventana. También puedes guardarla manualmente.
- **Activar salida virtual automáticamente:** opcional, desactivada de
  fábrica. Tras aceptarla y guardar preferencias, en la próxima apertura
  intenta restaurar ambas palancas y habilitar la salida. Espera hasta
  30 segundos a que aparezcan los dispositivos, y solo activa si ambas
  huellas de ruta SDL coinciden de manera única y los ejes son válidos.
  Si vJoy está ocupado/no disponible, si la ruta de un origen no se puede
  obtener o si los IDs no coinciden, queda en vista previa. No reintenta
  automáticamente tras desconexión de una salida activa.
- **Iniciar en la bandeja con Windows:** abre la aplicación en segundo
  plano cuando la entrada de inicio de Windows la ejecuta.
- **Minimizar a la bandeja al cerrar con X:** está activada por defecto.
  Al cerrar la ventana, permanece la salida de ejes, botones y POV.
  No hace falta dejar la ventana visible. Si la bandeja no está disponible,
  el cierre es completo. Un diagnóstico en curso se cancela al ocultar la
  ventana para evitar tomar muestras sin seguir las instrucciones.

Pulsa **Guardar preferencias** para aplicar las casillas. Los archivos quedan en
`%LOCALAPPDATA%\StickTuner\preferences.json` y `last_session.json`; no
se guardan los perfiles en la carpeta del EXE y no se modifica el driver ni
los perfiles de juego. El código obtiene la ruta del joystick de la SDL que
ya usa pygame y almacena una huella local de ruta/GUID, no el ID SDL temporal.
Mantén los dos T.16000M en sus mismos puertos USB; si cambias de puerto o
intercambias físicamente dos unidades idénticas, verifica sus lados y guarda
de nuevo. La ruta no equivale a un número de serie de hardware y no siempre
está expuesta por SDL. Si falta, se restauran los parámetros pero la asignación
y la activación son manuales; nunca se adivina el lado por el orden USB.

El icono se encuentra en el área de notificación de Windows, posiblemente
dentro del desplegable de iconos ocultos. Haz clic para volver a abrir.
Clic derecho: **Abrir StickTuner**, **Detener salida virtual**
y **Salir completamente**. Salir completamente intenta neutralizar los vJoy
y libera el controlador. La app evita abrir una segunda instancia para no
competir por los mismos dispositivos. La activación automática está destinada
a uso voluntario: verifica el perfil y el estado de la nave antes de usarlo.

## Idioma (v2.2.0)
Entra en **Inicio y bandeja → Idioma / Language**, selecciona Español o English
y después elige **Salir completamente** desde la bandeja; vuelve a abrir
StickTuner para aplicar el idioma. Se guarda en `%LOCALAPPDATA%\StickTuner\language.json`.
No se modifica el perfil, el emparejamiento de ejes, el formato CSV ni el registro
de inicio. El cambio no reinicia automáticamente la aplicación ni detiene por
sí mismo la salida vJoy. Los mensajes del sistema o de drivers pueden seguir
el idioma de Windows o de Qt.

## HidHide (opcional)
HidHide es un controlador y herramienta de configuración externos; no se
distribuye ni se configura automáticamente con StickTuner. Permite evitar que
los juegos reciban simultáneamente el joystick físico y el virtual.
1. En Configuration Client → **Applications**, autoriza la ruta exacta de
   `StickTuner.exe` (o el Python que ejecuta el código fuente).
2. En **Devices**, selecciona solo las palancas físicas que deseas ocultar;
   deja visibles vJoy 1 y 2, y activa el ocultamiento.
3. Reinicia las aplicaciones afectadas cuando corresponda. Comprueba que
   StickTuner sigue leyendo los físicos y que los virtuales responden en
   `joy.cpl`. Reasigna el juego a los vJoy tras respaldar los bindings.

## Inicio rápido (Windows 11)
1. Extrae el ZIP a una carpeta de tu PC; no ejecutes los BAT desde el ZIP.
2. Instala Python 3.12 **de 64 bits** desde https://www.python.org/downloads/
   (incluye el lanzador `py`; selecciona la opción de añadir Python a PATH).
3. Ejecuta `instalar.bat`. Instala las dependencias en un entorno virtual local
   llamado `.venv`. Esta instalación inicial requiere Internet.
4. Conecta ambos T.16000M por USB y ejecuta `iniciar.bat`.
5. Para probar sin hardware: `iniciar_demo.bat`. El encabezado indica SIMULACIÓN.

No requiere cuenta ni Internet durante la ejecución. El monitor y la vista previa no requieren controladores adicionales. La salida virtual real requiere vJoy instalado por separado (puede requerir administrador durante su instalación).

### Alternativa manual (PowerShell, desde la carpeta del proyecto)
```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
# Para modo demo:
.\.venv\Scripts\python.exe main.py --demo
```

## Identifica las palancas y los ejes
- Cada dispositivo se identifica con su ID de instancia SDL de la sesión; dos
  T.16000M pueden tener el mismo nombre y GUID, pero IDs diferentes.
- Mueve solo una palanca. Observa qué tarjeta responde y cambia su nombre a
  “Izquierdo” o “Derecho” en el campo superior. No se supone un lado por orden USB.
- Mueve cada eje individualmente. La asignación inicial es 0=X, 1=Y, 2=giro,
  3=deslizante; **confirma esto en tu equipo**. SDL/controladores pueden enumerar
  los ejes en otro orden. Cámbialos en el desplegable de cada eje.
- El deslizante no retorna físicamente al centro: se mide su recorrido, pero se
  excluyen deriva, jitter de reposo y deadzone de centrado. Los ejes extra pueden
  asignarse como “Otro (centrado)” o “Ignorar”.
- Los porcentajes representan la lectura de SDL: -100% a +100%, con 0% nominal
  en el centro. La dirección del gráfico corresponde al signo numérico SDL, no
  necesariamente al eje de la nave. El monitor continúa mostrando la señal original; la corrección virtual se configura en una pestaña aparte.
- La escala XY y la escala Y del historial permiten ampliar ±10% o ±2% para ver
  pequeñas desviaciones. La lectura numérica sigue siendo de rango completo.
- “Dentro/Fuera” compara la posición actual con la DZ visual por eje (2% inicial).
  Una lectura fuera de ese umbral al mover voluntariamente la palanca es normal;
  NO es una detección de drift. El diagnóstico se realiza con las manos fuera.

## Diagnóstico de 43 segundos
Pulsa **Iniciar diagnóstico**, confirma que los roles corresponden a tus ejes,
y sigue la indicación en pantalla para ambos joysticks:
1. **10 s de reposo:** no toques las palancas ni el giro.
2. **15 s de recorrido:** mueve todos los ejes lentamente a ambos extremos,
   incluyendo el slider.
3. **3 retornos × 6 s:** durante los primeros 4 s de cada ciclo mueve y suelta
   las palancas; mantenlas quietas durante los últimos 2 s (la pantalla indica
   el momento de registrar). Intenta aproximarte al centro desde distintas
   direcciones. No centres manualmente la palanca durante la medición.

Si una conexión cambia, la prueba se cancela. Los resultados se mantienen en RAM
hasta otra prueba, cambio de modo o cierre. En simulación las fases de movimiento
y reposo se activan automáticamente.

### Interpretar los resultados
| Campo | Definición |
|---|---|
| Centro | Mediana de los valores durante el reposo, con signo. |
| Jitter | Percentil 95 menos percentil 5 durante el reposo (puntos porcentuales). |
| Retorno | Mayor valor absoluto de las medianas de los tres retornos. |
| Pico absoluto | Mayor desviación respecto a cero en reposo o en los retornos. |
| DZ sugerida | Pico absoluto + 0,5 puntos; redondeada hacia arriba a 0,1%, tope 100%. |
| Min/Máx | Extremos observados en el tramo de recorrido. |

Avisos heurísticos: deriva cuando |centro| ≥ 0,5%, jitter ≥ 0,5%, retorno ≥ 1%,
recorrido incompleto si no llega a -90% y +90% y revisar prueba si DZ ≥ 10%.
Son indicadores orientativos, no tolerancias oficiales de Thrustmaster. La DZ
sugerida es conservadora: si tocaste una palanca durante la medición, puede quedar
sobrestimada. Repite varias veces y compara. El programa no distingue por sí solo
un sensor defectuoso de una mano encima del joystick o de calibración del driver.
Si el eje está estable pero el juego sigue recibiendo movimiento, revisa bindings,
inversión, zona muerta, curvas y perfiles del juego.

Ejemplo: centro +1,20%, jitter 0,40%, pico observado 1,80% → DZ sugerida 2,30%.
Puedes elegir “Usar DZ solo en monitor” para ver los umbrales visuales recomendados.
**No se aplica ningún valor a Windows, al hardware ni al juego.** Si quieres
configurarlo en tu juego o simulador, comprueba cómo representa la zona muerta el juego
(porcentaje/normalizado) y las opciones disponibles por dispositivo y eje.

## Nuevo en v2.0: corrección en tiempo real

La pestaña **Corrección / vJoy** conserva las lecturas físicas y calcula
una salida corregida separada. Puedes probarla completamente en vista previa
sin instalar vJoy, incluso en modo simulación.

1. En Monitor identifica las palancas y renómbralas Izquierdo/Derecho.
2. En Corrección elige el origen físico para **vJoy 1** (izquierdo) y
   **vJoy 2** (derecho). Se requiere seleccionar dos T.16000M distintos.
   No se reutilizan IDs SDL guardados: dos unidades iguales pueden cambiar
   de orden USB. Verifica siempre cada lado moviendo sus ejes.
3. Asigna a X, Y, Giro y Slider cuatro índices SDL distintos, o usa
   **Copiar ejes de Monitor** tras confirmar los roles en esa pestaña.
4. Suelta la palanca por al menos un segundo y pulsa **Centrar X/Y/giro**.
   Se captura la mediana de hasta un segundo de muestras físicas. La función
   rechaza ventanas con menos de 20 muestras, oscilación pico a pico >2 puntos
   porcentuales o centros fuera de ±25%. El slider no se centra.
5. Ajusta deadzone, ganancia, curva e inversión, observando Físico y Salida.
   El diagnóstico sigue midiendo valores físicos sin corrección.
6. Usa **Guardar perfil JSON** para guardar ambos juegos de parámetros y mapas
   en un archivo local de tu elección. Puedes guardar varios perfiles y
   cargarlos con **Cargar perfil JSON**. En v2.1.0 la configuración válida también se conserva en la última sesión local; la asignación se restaura únicamente si ambas identidades físicas coinciden. La activación automática es opcional.
7. Para aplicar las salidas a aplicaciones externas, configura vJoy según
   la sección siguiente y activa explícitamente la salida.

| Parámetro | Comportamiento |
|---|---|
| Centro | ±25% de entrada SDL; reajusta cada semirrecorrido para preservar extremos. |
| Deadzone | 0–50% del semirrecorrido ya corregido; fuera del umbral se remapea a escala completa. |
| Ganancia | 10–200%; 100% neutral; >100% satura antes; <100% limita salida máxima. |
| Curva | 0,30–3,00; 1 lineal; >1 suaviza cerca del centro; <1 amplifica movimientos pequeños. |
| Invertir | Cambia el sentido del eje. |
| Slider | Sin centro ni DZ; ganancia y curva sobre posición unipolar (0 a 100%), inversión opcional. |

Los valores iniciales son identidad (centro/deadzone cero, ganancia 100%,
curva 1, sin inversión). Si copias la DZ del diagnóstico, se usa el valor
físico recomendado como punto de partida conservador. Tras recentrar puede
ser razonable reducirlo, comprobando la salida en reposo. Los botones 1–16
y el primer POV de cada origen se transmiten directamente a su vJoy,
sin macros ni teclas simuladas.

## Configurar vJoy para Windows 11

La salida virtual **no está incluida en el driver de StickTuner** y no se
instala automáticamente. Si solo quieres diagnóstico o vista previa,
no necesitas este paso.

1. Descarga vJoy únicamente desde la publicación del proyecto:
   https://github.com/BrunnerInnovation/vJoy/releases
   La versión 2.2.2.0 declara soporte Win10/Win11 y firma atestada. Comprueba
   la firma digital del instalador en Propiedades antes de ejecutarlo.
   Si Windows bloquea el controlador, no desactives Secure Boot, integridad
   de memoria ni la firma de controladores: mantén el modo previo y revisa
   compatibilidad con tu edición de Windows.
2. Instala el driver x64 y su SDK/utilidades si se ofrecen; reinicia si el
   instalador lo pide. Abre **Configure vJoy**. Si ya utilizas vJoy con otro
   programa, cierra ese feeder y respalda su configuración; no reemplaces sus
   dispositivos sin evaluar los bindings existentes.
3. Configura los IDs **1 y 2**, ambos habilitados, con ejes **X, Y, Rz y
   Slider (primero)**, 16 botones y **1 POV continuo (Continuous)**, sin POV
   discreto. Desactiva ejes extra para evitar confusiones. Aplica los cambios.
4. En Windows ejecuta `joy.cpl` (Win+R); deberían aparecer ambos joysticks
   físicos y ambos vJoy. Cierra cualquier feeder que tenga vJoy 1/2 ocupado.
5. Abre StickTuner. Si no encuentra automáticamente el SDK en
   `C:\Program Files\vJoy\x64\vJoyInterface.dll`, usa **Elegir DLL x64**
   y selecciona el DLL instalado por ese mismo paquete. Puede estar en otra
   subcarpeta del SDK. No descargues DLL sueltos de sitios de terceros.
6. Pulsa **Verificar vJoy 1 y 2**; comprueba disponibilidad y capacidades
   sin adquirir ni escribir los dispositivos. Si falla, revisa el mensaje.
7. Selecciona ambos T.16000M, confirma sus ejes, ajusta perfiles y pulsa
   **Activar salida virtual**. Solo se permite en modo hardware real.
   El diagnóstico no puede iniciarse durante la emisión. Mantén la app abierta
   y comprueba en joy.cpl que las señales cambian en los dos vJoy correctos.

La configuración se bloquea mientras la salida está activa. Detén la salida,
ajusta y reactiva cuando estés fuera de una situación de juego delicada.
Por defecto el monitor no se autoarranca ni autoactiva; en v2.1.0 puedes habilitarlo explícitamente desde Inicio y bandeja. Solo adquiere vJoy 1 y 2.
Al detener, cerrar normalmente o detectar desconexión/error, intenta neutralizar
ejes al punto medio, liberar botones y POV y liberar ambos dispositivos.
Si el controlador falla o hay cierre forzado no se puede garantizar la
neutralización; comprueba joy.cpl y desconecta los bindings virtuales si procede.
El centro del slider virtual no implica necesariamente acelerador cero en el juego.

### Juegos, simuladores y herramientas de asignación

- Respalda antes tus perfiles/bindings. Inicia StickTuner y activa la salida
  antes de abrir el juego o la herramienta de asignación para identificar los vJoy.
- En el juego vuelve a asignar los ejes y botones de los vJoy 1/2,
  moviendo una palanca a la vez. Quita las asignaciones físicas duplicadas
  (solo las que efectivamente se reemplacen). La numeración que usa el juego
  puede diferir de la ID vJoy. Si no quieres doble deadzone, ajusta la del juego
  una vez comprobada la de la app.
- En tu herramienta de asignación (p. ej., JoyToKey), identifica los dos vJoy en sus opciones de dispositivos,
  y asigna las teclas al vJoy correspondiente (los 16 botones y POV pasan sin
  modificación). Desactiva los mappings duplicados de las palancas físicas.
  Si usas ejes como teclas, conserva o ajusta el umbral digital de la herramienta:
  es distinto de la deadzone de entrada de StickTuner.
- StickTuner no oculta dispositivos físicos ni altera los perfiles de
  ninguna aplicación. Si el juego detecta ambos durante la asignación,
  revisa manualmente el número de joystick. Si necesitas filtrado de
  dispositivos hacia aplicaciones, conviene configurarlo aparte y verificar
  que StickTuner conserve acceso físico; no es parte de esta versión.
- Verifica primero en Windows, luego la herramienta de asignación, y finalmente en un lugar
  seguro del juego o simulador. La exacta detección y compatibilidad dependen
  de tu hardware, driver, versión del sistema y juego.

**Validación:** esta edición conserva el motor anterior y añade pruebas unitarias de migración y registro de inicio. El script de construcción ejecuta las pruebas unitarias, las pruebas GUI simuladas y una prueba de apertura del EXE. La compilación y la integración con vJoy/HidHide y los joysticks reales requieren Windows; no se han verificado en este entorno.
Referencia del SDK: https://github.com/shauleiz/vJoy/blob/master/SDK/inc/vjoyinterface.h

## Historial y archivos CSV
Muestreo por temporizador objetivo ≈60 Hz; la tasa real depende del SO y la carga.
La interfaz se refresca aproximadamente 20 veces por segundo. El historial en
memoria conserva los últimos 60 s por dispositivo. Selecciona 10, 30 o 60 s y
un joystick para visualizarlos. Exportar historial guarda el búfer completo de
todos los dispositivos con muestras disponibles, no solo la ventana mostrada.
Los nombres/roles del historial son los vigentes al exportar.
La pestaña Diagnóstico permite exportar un resumen por eje. Se incluyen ID,
nombre, GUID, identificación como real/simulado y fecha UTC. CSV UTF-8 con BOM,
separador coma, decimal punto. En Excel de Chile, si no separa correctamente
las columnas, importa desde **Datos > Desde texto/CSV** y elige coma y UTF-8.

## Crear el EXE
Ejecuta **generar_exe.bat** desde Windows 11. Instala PyInstaller y dependencias,
ejecuta las pruebas unitarias y las pruebas GUI simuladas, y crea:
```
dist\StickTuner\StickTuner.exe
```
Conserva la carpeta completa `dist\StickTuner` (incluye las DLL y otras
dependencias necesarias). Puedes copiarla a otro Windows x64 compatible. Una
vez generado, no requiere Python instalado en el equipo de destino. No está
firmado digitalmente; Windows podría mostrar una advertencia.
Se eligió `--onedir` por arranque y depuración más sencillos. Si prefieres un único
archivo, reemplaza `--onedir` por `--onefile` y lo encontrarás en
`dist\StickTuner.exe`; conserva la opción `--windowed` para no abrir consola.
No es posible generar el ejecutable nativo Windows desde un host Linux con PyInstaller. Puedes reutilizar Python 3.12 ya instalado; no reinstales Python. Sigue la sección de migración para autorizar el nuevo ejecutable en HidHide.

## Solución de problemas
- En Windows pulsa Win+R, escribe `joy.cpl` y comprueba que detecta ambas palancas.
  Si no aparecen, verifica USB/controlador antes de iniciar el monitor.
- Desconecta y reconecta el joystick; el monitor detecta cambios de SDL. Puede
  recibir un ID nuevo; vuelve a identificarlo y asigna sus roles. Una tarjeta
  desconectada conserva su historial hasta 60 s y después desaparece.
- Si SDL no inicia, la pantalla muestra el error y permite entrar a simulación.
- Si la aplicación se cierra, ejecuta el .py usando PowerShell para ver errores.
- En caso de diagnóstico dudoso, confirma que soltaste las palancas y que cada
  eje está correctamente identificado. Un valor saturado puede indicar un slider
  mal clasificado o movimiento durante la prueba, no necesariamente drift.

## Código y pruebas
- `main.py`: interfaz Qt, lectura periódica, gráficas, CSV y diagnóstico.
- `backend.py`: acceso SDL de solo lectura y simulación explícita.
- `analysis_core.py`: fases de prueba y cálculos estadísticos independientes.
- `correction_core.py`: ganancia, centrado, deadzone, curva, inversión y perfiles.
- `correction_ui.py`: pestaña de corrección, selección de orígenes y control de emisión.
- `vjoy_output.py`: interfaz opcional al DLL x64 de vJoy, mediante ctypes.
- `startup_core.py`: preferencias, persistencia local, emparejamiento y registro de inicio.
- `startup_ui.py`: restauración, preferencias y bandeja.
- `sdl_identity.py`: huella de ruta de dispositivo obtenida de SDL.
- `tests/test_startup.py`: pruebas de preferencias, sesión, identidad y registro simulado.
- `tests/ui_startup.py`: prueba GUI simulada de restauración, salida y cierre a bandeja.
- `tests/test_core.py`: tests de cálculos, ejes, fases y simulación doble.
- `tests/test_correction.py`: transformación, perfiles, salida doble con SDK ficticio y parada ante errores.
- `tests/ui_smoke.py`: prueba de integración de GUI y exportación en demo.
- `tests/ui_correction.py`: centrado, perfil, simulación sin salida, activación con SDK ficticio y parada por desconexión.
- `requirements*.txt`, scripts BAT: instalación y empaquetado.

Validación local:
```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe main.py --smoke-test
.\.venv\Scripts\python.exe tests\ui_smoke.py
.\.venv\Scripts\python.exe tests\ui_correction.py
.\.venv\Scripts\python.exe tests\ui_startup.py
```
El diagnóstico físico únicamente lee el estado informado por SDL, no accede a valores eléctricos directamente. La pestaña Corrección calcula una señal virtual y, solo tras activación explícita, la emite a vJoy. No instala drivers, no modifica registro ni calibración física; los CSV y perfiles JSON se escriben cuando el usuario los guarda.
