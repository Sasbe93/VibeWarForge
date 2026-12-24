#!/usr/bin/env python3
"""Fetch and build the public external dependencies WarSkillForge checks need into git-ignored external/.

Installs:
  - external/wc3data/warpack-stock-data-0.0.1/data/  (stock SLK tables from crates.io warpack-stock-data 0.0.1)
  - external/jass/{common.j,Blizzard.j,common.ai}  (public JASS headers from cipherxof/war3-types)
  - external/pjass/pjass  (built from source from https://github.com/lep/pjass; or pjass.exe release on Windows)
  - $VWF_KOKORO_DIR (default ~/tts/kokoro)/{kokoro-v1.0.onnx,voices-v1.0.bin}  (Kokoro-82M TTS model, Apache-2.0)

Nothing downloaded into external/ is ever committed (external/ is git-ignored).
Usage: python3 tools/wc3/fetch_external.py [--no-voice] [--skip-pjass] [--external-dir DIR] [--kokoro-dir DIR]
"""
import argparse
import os
import shutil
import subprocess
import sys
import tarfile
import tempfile
import urllib.request

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))

WARPACK_CRATE_URL = 'https://static.crates.io/crates/warpack-stock-data/warpack-stock-data-0.0.1.crate'
JASS_RAW_BASE = 'https://raw.githubusercontent.com/cipherxof/war3-types/master/scripts'
JASS_FILES = (('common.j', 'common.j'), ('blizzard.j', 'Blizzard.j'), ('common.ai', 'common.ai'))
PJASS_REPO = 'https://github.com/lep/pjass'
PJASS_WIN_URL = 'https://github.com/lep/pjass/releases/download/release-2026-10-13/pjass.exe'
KOKORO_BASE = 'https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0'
KOKORO_FILES = ('kokoro-v1.0.onnx', 'voices-v1.0.bin')


def download(url, dest):
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    tmp = dest + '.part'
    req = urllib.request.Request(url, headers={'User-Agent': 'WarSkillForge-fetch-external/1.0'})
    with urllib.request.urlopen(req, timeout=120) as resp, open(tmp, 'wb') as out:
        shutil.copyfileobj(resp, out)
    os.replace(tmp, dest)


def fetch_stock_data(ext_dir):
    target = os.path.join(ext_dir, 'wc3data', 'warpack-stock-data-0.0.1', 'data')
    if os.path.isfile(os.path.join(target, 'units', 'unitbalance.slk')):
        print('OK  stock SLK data already present:', target)
        return
    wc3data = os.path.join(ext_dir, 'wc3data')
    os.makedirs(wc3data, exist_ok=True)
    with tempfile.TemporaryDirectory() as td:
        crate = os.path.join(td, 'warpack-stock-data-0.0.1.crate')
        print('DL ', WARPACK_CRATE_URL)
        download(WARPACK_CRATE_URL, crate)
        with tarfile.open(crate, 'r:gz') as tf:
            tf.extractall(wc3data, filter='data')
    if not os.path.isfile(os.path.join(target, 'units', 'unitbalance.slk')):
        raise RuntimeError(f'expected stock data not found at {target}')
    print('OK  installed stock SLK data:', target)


def fetch_jass_headers(ext_dir):
    jass_dir = os.path.join(ext_dir, 'jass')
    os.makedirs(jass_dir, exist_ok=True)
    for src_name, dest_name in JASS_FILES:
        dest = os.path.join(jass_dir, dest_name)
        if os.path.isfile(dest):
            print('OK  JASS header already present:', dest)
            continue
        url = f'{JASS_RAW_BASE}/{src_name}'
        print('DL ', url)
        download(url, dest)
        print('OK  installed:', dest)


def fetch_pjass(ext_dir):
    pjass_bin = os.path.join(ext_dir, 'pjass', 'pjass')
    if os.path.isfile(pjass_bin) or os.path.isfile(pjass_bin + '.exe'):
        print('OK  pjass already present:', pjass_bin)
        return
    os.makedirs(os.path.dirname(pjass_bin), exist_ok=True)
    if os.name == 'nt' and not shutil.which('make'):
        dest = pjass_bin + '.exe'
        print('DL ', PJASS_WIN_URL)
        download(PJASS_WIN_URL, dest)
        print('OK  installed pjass.exe:', dest)
        return
    missing_tools = [t for t in ('git', 'make', 'bison', 'flex') if not shutil.which(t)]
    if not (shutil.which('cc') or shutil.which('gcc') or shutil.which('clang')):
        missing_tools.append('cc/gcc')
    if missing_tools:
        raise RuntimeError(
            'cannot build pjass from source, missing build tools: ' + ', '.join(missing_tools)
            + ' (install e.g. build-essential bison flex on Debian/Ubuntu, then re-run)'
        )
    with tempfile.TemporaryDirectory() as td:
        print('GIT', PJASS_REPO)
        subprocess.run(['git', 'clone', '--depth', '1', PJASS_REPO, td], check=True)
        subprocess.run(['make', '-C', td], check=True)
        built = os.path.join(td, 'pjass')
        if not os.path.isfile(built):
            built = os.path.join(td, 'pjass.exe')
        shutil.copy2(built, pjass_bin + ('.exe' if built.endswith('.exe') else ''))
    print('OK  built pjass:', pjass_bin)


def fetch_kokoro(kokoro_dir):
    os.makedirs(kokoro_dir, exist_ok=True)
    for name in KOKORO_FILES:
        dest = os.path.join(kokoro_dir, name)
        if os.path.isfile(dest):
            print('OK  Kokoro file already present:', dest)
            continue
        url = f'{KOKORO_BASE}/{name}'
        print('DL ', url)
        download(url, dest)
        print('OK  installed:', dest)


def main():
    ap = argparse.ArgumentParser(description='Fetch public external dependencies for WarSkillForge.')
    ap.add_argument('--external-dir', default=os.path.join(ROOT, 'external'), help='Target external/ directory')
    ap.add_argument('--kokoro-dir', default=os.path.expanduser(os.environ.get('VWF_KOKORO_DIR', '~/tts/kokoro')),
                    help='Target directory for Kokoro TTS model files')
    ap.add_argument('--no-voice', action='store_true', help='Skip downloading the ~350 MB Kokoro TTS model files')
    ap.add_argument('--skip-pjass', action='store_true', help='Skip building/downloading pjass')
    args = ap.parse_args()

    os.makedirs(args.external_dir, exist_ok=True)
    fetch_stock_data(args.external_dir)
    fetch_jass_headers(args.external_dir)
    if not args.skip_pjass:
        fetch_pjass(args.external_dir)
    if not args.no_voice:
        fetch_kokoro(args.kokoro_dir)
    print('Done. External dependencies ready in', args.external_dir)


if __name__ == '__main__':
    try:
        main()
    except RuntimeError as e:
        print('ERROR:', e, file=sys.stderr)
        sys.exit(1)
