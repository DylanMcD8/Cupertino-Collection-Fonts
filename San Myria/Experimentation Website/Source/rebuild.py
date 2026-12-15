from pathlib import Path
import os, tempfile, runpy
from build import make, names, save_collection
if __name__=='__main__':
    cwd=Path.cwd()
    site=Path(__file__).resolve().with_name('site.py')
    with tempfile.TemporaryDirectory() as tmp:
        try:
            os.chdir(tmp)
            for w in names:
                make(w)
                make(w,True)
            faces = [Path('SanMyriaPro-'+w+'.ttf') for w in names]
            save_collection(faces, site.parents[2] / 'San Myria Pro.ttc')
            runpy.run_path(str(site))
        finally:
            os.chdir(cwd)
