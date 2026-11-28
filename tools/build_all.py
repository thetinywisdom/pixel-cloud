"""Rebuilds everything the package ships from the generator in this folder:
    src/data/*.js   the frames the JavaScript library draws
    assets/default  the art kit for the default size (CSS, PNG sheets, app files, items)
    assets/tiny     the same for the tiny cloud
Run from anywhere:  python3 tools/build_all.py      (needs Python 3 and Pillow: pip install pillow)"""
import os, shutil, subprocess, sys
TOOLS = os.path.dirname(os.path.abspath(__file__)); PKG = os.path.dirname(TOOLS)
run = lambda *a: subprocess.run([sys.executable, *a], cwd=TOOLS, check=True)
run("export.py"); run("export.py", "tiny"); run("build_data.py", PKG)
assets = os.path.join(PKG, "assets"); shutil.rmtree(assets, ignore_errors=True)
skip = shutil.ignore_patterns("source", "tiny")          # the generator lives in tools/, not twice
shutil.copytree(os.path.join(TOOLS, "dist"), os.path.join(assets, "default"), ignore=skip)
shutil.copytree(os.path.join(TOOLS, "dist", "tiny"), os.path.join(assets, "tiny"), ignore=shutil.ignore_patterns("source"))
shutil.rmtree(os.path.join(TOOLS, "dist"))
for d in ("default", "tiny"):                             # the kit's README talks about source/: point at tools/
    p = os.path.join(assets, d, "README.md"); s = open(p).read()
    s = s.replace("source/", "tools/").replace("`../README.md`", "`../default/README.md`").replace("is in\n`tiny/`", "is in\n`../tiny/`")
    open(p, "w").write(s)
print("done: src/data, assets/default, assets/tiny")
