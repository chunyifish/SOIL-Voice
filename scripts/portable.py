"""Build single-file Windows launchers from SHA-256 verified release ZIPs."""
from pathlib import Path
from hashlib import file_digest
import argparse, subprocess, tempfile, zipfile, os

packages = {
    'SOIL-Voice-Local-Portable-v0.1.2': ('SOIL-Voice.exe', 'dd7ac503b123c8fc8db6ab584cc5d9a6decc9757efd60d89c06585f1403f8377'),
    'SOIL-Voice-Cloud-Portable-v0.1.2': ('SOIL-Voice-Cloud.exe', 'fa41e888cbcc7ae47476871556b3d7164ad793c4e24cb6b98aafb48a6f22e46f'),
}

def sha(path):
    with path.open('rb') as stream:
        return file_digest(stream, 'sha256').hexdigest()

def build(archive, icon, dest, name=None, exe=None, expected_sha256=None):
    digest = sha(archive)
    if name and exe:
        if expected_sha256 and digest.lower() != expected_sha256.strip().lower():
            raise ValueError(f'Archive SHA-256 mismatch: expected {expected_sha256}, got {digest}')
    else:
        name, exe = next(((n,e) for n,(e,h) in packages.items() if digest == h), (None,None))
        if not name:
            raise ValueError('Unexpected release archive hash')
    dest.mkdir(exist_ok=True, parents=True)
    out = dest / (name+'.exe')
    if out.exists():
        raise FileExistsError(out)
    with tempfile.TemporaryDirectory(dir=dest) as tmp:
        root = Path(tmp)
        with zipfile.ZipFile(archive) as z:
            z.extractall(root)
        [source] = root.iterdir()
        if not (source/exe).is_file():
            raise ValueError('Missing application')
        script = root/'portable.nsi'
        script.write_text(rf'''Unicode true
Name "{name}"
OutFile "{out}"
Icon "{icon}"
RequestExecutionLevel user
SetCompressor /SOLID lzma
SetCompressorDictSize 32
SilentInstall silent
AutoCloseWindow true
Section
  InitPluginsDir
  SetOutPath "$PLUGINSDIR\app"
  File /r "{source}\*.*"
  IfErrors failed
  ClearErrors
  ExecWait '"$PLUGINSDIR\app\{exe}"' $0
  IfErrors failed
  SetErrorLevel $0
  Goto done
  failed:
  MessageBox MB_ICONSTOP "Unable to unpack or launch {name}. Check available temporary space."
  SetErrorLevel 1
  done:
  SetOutPath "$TEMP"
SectionEnd
''', encoding='utf-8-sig')
        subprocess.run([os.environ.get('MAKENSIS','makensis'),'/V2',str(script)],check=True)
    out.with_suffix('.exe.sha256').write_text(f'{sha(out)}  {out.name}\n',encoding='ascii')
    print(out, out.stat().st_size,flush=True)

if __name__=='__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('archive')
    parser.add_argument('icon')
    parser.add_argument('dest')
    parser.add_argument('--name')
    parser.add_argument('--exe')
    parser.add_argument('--sha256')
    args = parser.parse_args()
    build(Path(args.archive).resolve(), Path(args.icon).resolve(), Path(args.dest).resolve(),
          name=args.name, exe=args.exe, expected_sha256=args.sha256)
