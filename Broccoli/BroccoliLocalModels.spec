# -*- mode: python ; coding: utf-8 -*-
# BroccoliLocalModels.app (2026-12-06) — the process the models downloaded in Settings › Models › Local models
# run in (local_mlx_worker.py: speech to text, the voice detector, the noise remover, mlx-lm's chat server).
#
# Broccoli.spec builds it by itself and puts it into Broccoli.app/Contents/Helpers; nothing to run by hand.
# It is built with the MLX runtime's OWN Python (mlx_runtime/env, made by MLX_MACOS=14.0 mlx_runtime/build.sh, plus
# mlx_runtime/requirements-build.txt), never with the project's .venv: MLX brings its own numpy, transformers …
# and Broccoli itself never imports any of it (local_mlx.py starts this program as a separate process).
# By hand, from this folder (its own PyInstaller cache, so the .venv's builds are never mixed with it —
# PyInstaller's cache is shared by every Python 3.11 environment otherwise):
#     PYINSTALLER_CONFIG_DIR=build/local_models/pyinstaller mlx_runtime/env/bin/python -m PyInstaller \
#         --noconfirm --clean --distpath build/local_models/dist --workpath build/local_models/work BroccoliLocalModels.spec
#
# Why an app of its own and not a fifth program in Contents/MacOS: its libraries are other versions of the
# ones Broccoli ships (numpy 2.4 against 2.2 …), so they cannot share Broccoli's Contents/Frameworks; as a
# nested app (Contents/Helpers) it keeps its own Frameworks / Resources, and codesign treats it as nested code.
# Signing: Ryan's script signs it with the rest (step 4: every Mach-O file, executables with entitlements.plist;
# step 5: every .app / .framework from the inside out). It needs no entitlement of its own beyond the app's.

import os
import re
import subprocess
from pathlib import Path
from PyInstaller.utils.hooks import collect_data_files, collect_dynamic_libs, collect_submodules, copy_metadata

SPEC_DIR = Path(SPECPATH)

import mlx as _mlx
import mlx_audio as _mlx_audio
import mlx_lm as _mlx_lm
from importlib.metadata import version as _installed_version

# The versions the worker was written and tested with (mlx_runtime/requirements.txt): another one stops here
_pins = dict(re.findall(r'^([A-Za-z0-9_.-]+)==([^\s#]+)', (SPEC_DIR / 'mlx_runtime' / 'requirements.txt').read_text(), re.M))
_wrong = [f'{name} {_installed_version(name)} (wanted {wanted})' for name, wanted in _pins.items()
          if _installed_version(name) != wanted]
if _wrong:
    raise SystemExit('The MLX runtime used for the build is not the one in mlx_runtime/requirements.txt: ' + ', '.join(_wrong)
                     + '. Make it again: rm -rf mlx_runtime/env && MLX_MACOS=14.0 mlx_runtime/build.sh && '
                       'mlx_runtime/env/bin/pip install -r mlx_runtime/requirements-build.txt')

_version = re.search(r"^VERSION\s*=\s*['\"]([^'\"]+)['\"]", (SPEC_DIR / 'Broccoli.py').read_text(encoding='utf-8'), re.M)
__version__ = _version.group(1)

# The oldest macOS MLX's own library is built for (read from libmlx.dylib, as Broccoli.spec reads Qt's)
_libmlx = Path(_mlx.__path__[0]) / 'lib' / 'libmlx.dylib'
_minos = re.search(r'^\s*minos\s+([0-9.]+)', subprocess.run(['otool', '-l', str(_libmlx)], check=True,
                                                            capture_output=True, text=True).stdout, re.M)
MLX_MINIMUM_MACOS = _minos.group(1) if _minos else '14.0'

hiddenimports = (
    # a model's code is imported by its name from its config.json (mlx_lm.models.<type>,
    # mlx_audio.stt.models.<type>, mlx_audio.vad …): every one of them is shipped
    # (of mlx-audio only what the worker uses: speech to text, the voice detector, the noise remover — its text to
    # speech, music and video parts are left out; some of them even ask Hugging Face things while being imported)
    collect_submodules('mlx_lm', filter=lambda name: '.tests' not in name)
    + [name for part in ('stt', 'vad', 'sts')
       for name in collect_submodules('mlx_audio.' + part, filter=lambda name: not re.search(r'\.(tests?|eval)(\.|$)', name))]
    + collect_submodules('mlx')
    + ['scipy.signal', 'numpy', 'safetensors', 'tokenizers', 'sentencepiece', 'jinja2', 'miniaudio']
)

datas = (
    # MLX's compiled GPU kernels (mlx/lib/mlx.metallib, 214 MB — found beside libmlx.dylib) and the headers
    # custom kernels are compiled against
    collect_data_files('mlx', includes=['lib/*.metallib', 'include/**/*', 'share/**/*'])
    + collect_data_files('mlx_audio', excludes=['**/tests/**', '**/*.py'])
    + collect_data_files('mlx_lm', excludes=['**/*.py'])
    # libraries that ask importlib.metadata for their own version or another's (transformers is done by its hook)
    + copy_metadata('mlx-lm', recursive=True)
    + copy_metadata('mlx-audio', recursive=True)
    + copy_metadata('mlx')
)
binaries = collect_dynamic_libs('mlx')

a = Analysis(
    ['local_mlx_worker.py'],
    pathex=[str(SPEC_DIR)],
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    # mlx-audio finds a model's code by listing the folders of mlx_audio/<stt|vad|sts>/models on disk: with its
    # sources shipped beside the compiled copy those folders are there (and match the modules)
    module_collection_mode={'mlx_audio': 'pyz+py'},
    excludes=['tkinter', '_tkinter', 'matplotlib', 'IPython', 'jupyter', 'notebook', 'pytest',
              'torch', 'torchvision', 'torchaudio', 'tensorflow', 'jax', 'flax', 'PyQt5', 'PyQt6', 'PySide6',
              'gradio', 'streamlit'],
    noarchive=False,
)
pyz = PYZ(a.pure)
exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='BroccoliLocalModels',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=True,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)
coll = COLLECT(exe, a.binaries, a.datas, strip=False, upx=False, name='BroccoliLocalModels')
app = BUNDLE(
    coll,
    name='BroccoliLocalModels.app',
    icon=None,
    bundle_identifier='com.ryanthehito.broccoli.localmodels',
    version=__version__,
    info_plist={
        'CFBundleShortVersionString': __version__,
        'CFBundleVersion': __version__,
        # started by Broccoli as a plain process: never a Dock icon, never a menu bar
        'LSBackgroundOnly': True,
        'LSUIElement': True,
        'LSMinimumSystemVersion': MLX_MINIMUM_MACOS,
    },
)
