"""Create a redistributable Windows onedir package after PyInstaller smoke tests."""
from importlib.metadata import distributions
from pathlib import Path
import hashlib
import shutil
import sys
import zipfile

ROOT = Path(__file__).resolve().parent
APP = ROOT / 'dist' / 'StickTuner'
OUT = ROOT / 'dist' / 'StickTuner-Windows-x64.zip'

def package():
    if not (APP / 'StickTuner.exe').is_file() or not (APP / '_internal').is_dir():
        raise RuntimeError('Missing PyInstaller onedir build')
    shutil.copy2(ROOT / 'LICENSE', APP / 'LICENSE')
    for name in ('README.md', 'README.es.md', 'CHANGELOG.md'):
        shutil.copy2(ROOT / name, APP / name)
    notices = APP / 'Third-party-licenses'
    notices.mkdir(exist_ok=True)
    manifest = ['Python runtime and installed build/runtime dependencies (separately licensed).',
                'Source: https://github.com/almiares/sticktuner',
                'Qt/PySide6 source: https://code.qt.io/cgit/pyside/pyside-setup.git/',
                'Qt libraries: https://code.qt.io/cgit/qt/',
                'The Qt DLLs are kept separate in _internal. External drivers are not included.',
                '']
    for dist in sorted(distributions(), key=lambda d: d.metadata['Name'].lower()):
        name = dist.metadata['Name']
        manifest.append(f'{name} {dist.version}')
        for field in ('License-Expression', 'License', 'Home-page', 'Project-URL'):
            for value in dist.metadata.get_all(field) or []:
                manifest.append(f'  {field}: {value}')
        for file in dist.files or []:
            parts = file.parts
            if '..' in parts or file.is_absolute():
                continue
            basename = file.name.lower()
            if not (any(part.lower() == 'licenses' for part in parts)
                    or basename.startswith(('license', 'licence', 'copying', 'notice', 'copyright'))):
                continue
            source = Path(dist.locate_file(file))
            if source.is_file():
                dest = notices / name / Path(*parts)
                dest.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(source, dest)
    python_license = Path(sys.base_prefix) / 'LICENSE.txt'
    if python_license.is_file():
        shutil.copy2(python_license, notices / 'Python-LICENSE.txt')
    (notices / 'DEPENDENCIES.txt').write_text('\n'.join(manifest), encoding='utf-8')
    (APP / 'START-HERE.txt').write_text(
        'StickTuner | Windows x64\n\n'
        'Extract the entire ZIP, then run StickTuner.exe. Keep _internal next to it.\n'
        'No Python installation required. vJoy and HidHide are separate optional drivers.\n'
        'The executable is unsigned. See README.md / README.es.md for setup.\n\n'
        'Extrae el ZIP completo y ejecuta StickTuner.exe. Conserva _internal junto al EXE.\n'
        'No requiere Python. vJoy y HidHide se instalan por separado.\n'
        'El ejecutable no tiene firma digital. Consulta README.es.md.\n',
        encoding='utf-8')
    with zipfile.ZipFile(OUT, 'w', zipfile.ZIP_DEFLATED, compresslevel=6) as archive:
        for file in sorted(APP.rglob('*')):
            if file.is_file():
                archive.write(file, file.relative_to(APP.parent))
    with zipfile.ZipFile(OUT) as archive:
        if archive.testzip() is not None or 'StickTuner/StickTuner.exe' not in archive.namelist():
            raise RuntimeError('Package validation failed')
    with OUT.open('rb') as stream:
        digest = hashlib.file_digest(stream, 'sha256').hexdigest()
    OUT.with_suffix('.zip.sha256').write_text(f'{digest}  {OUT.name}\n', encoding='ascii')
    print(f'{OUT.name}: {OUT.stat().st_size:,} bytes; SHA256 {digest}')

if __name__ == '__main__':
    package()
