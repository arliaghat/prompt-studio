"""Download Vosk browser runtime and package selected official models locally."""
import argparse, pathlib, urllib.request, tempfile, zipfile, tarfile
ROOT=pathlib.Path(__file__).resolve().parent
MODELS={'fa':'vosk-model-small-fa-0.42','en':'vosk-model-small-en-us-0.15','de':'vosk-model-small-de-0.15'}
def download(url,path):
    print('Downloading',url,flush=True)
    urllib.request.urlretrieve(url,path)
def main():
    p=argparse.ArgumentParser();p.add_argument('languages',nargs='*',default=['fa'],choices=None);a=p.parse_args()
    for lang in a.languages:
        if lang not in MODELS:p.error('Choose fa, en or de')
    (ROOT/'libs').mkdir(exist_ok=True);(ROOT/'models').mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=ROOT) as d:
        temp=pathlib.Path(d)
        runtime=ROOT/'libs/vosk.js'
        if not runtime.exists():
            download('https://cdn.jsdelivr.net/npm/vosk-browser@0.0.5/dist/vosk.js',temp/'vosk.js')
            (temp/'vosk.js').replace(runtime)
        for lang in a.languages:
            target=ROOT/'models'/f'{lang}.tar.gz'
            if target.exists():continue
            name=MODELS[lang];z=temp/(name+'.zip')
            download('https://alphacephei.com/vosk/models/'+name+'.zip',z)
            with zipfile.ZipFile(z) as archive, tarfile.open(temp/'model.tar.gz','w:gz',format=tarfile.USTAR_FORMAT) as out:
                dirs=set()
                for info in archive.infolist():
                    if info.is_dir():continue
                    relative=pathlib.PurePosixPath(info.filename).relative_to(name)
                    if '..' in relative.parts:raise ValueError('Unsafe archive')
                    entry=tarfile.TarInfo('model/'+str(relative));entry.size=info.file_size
                    for parent in reversed(pathlib.PurePosixPath(entry.name).parents):
                        name_dir=str(parent)
                        if name_dir!='.' and name_dir not in dirs:
                            directory=tarfile.TarInfo(name_dir);directory.type=tarfile.DIRTYPE;directory.mode=0o755;out.addfile(directory);dirs.add(name_dir)
                    with archive.open(info) as f:out.addfile(entry,f)
            (temp/'model.tar.gz').replace(target)
    print('Ready. Run python3 run.py')
if __name__=='__main__':main()
