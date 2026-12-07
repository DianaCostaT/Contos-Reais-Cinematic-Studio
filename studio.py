import argparse, json, pathlib, subprocess, shutil, sys
ROOT = pathlib.Path(__file__).resolve().parent
PRIVATE = ROOT / "private"
OUTPUT = ROOT / "output"
def init():
    for p in (PRIVATE, OUTPUT, ROOT/"assets", ROOT/"episodes"):
        p.mkdir(exist_ok=True)
def demo():
    init()
    p = PRIVATE/"demo.json"
    if p.exists(): raise SystemExit("Demo already exists")
    p.write_text(json.dumps({"width":720,"height":1280,"fps":24,"duration":8,"shots":[{"start":0,"end":8,"camera":"chase"}],"aircraft":{"path":[[0,0,0,5],[4,0,12,6],[8,3,24,7]]}}, indent=2),encoding="utf-8")
def render(manifest, blender):
    init()
    manifest = pathlib.Path(manifest).resolve()
    data = json.loads(manifest.read_text(encoding="utf-8"))
    from engine.manifest import validate
    validate(data)
    executable = shutil.which(blender) or blender
    target = OUTPUT/(manifest.stem+".mp4")
    subprocess.run([executable,"-b","--factory-startup","--python-exit-code","1","--python",str(ROOT/"engine"/"blender_render.py"),"--",str(manifest),str(target)],check=True)
    if not target.is_file(): raise RuntimeError("Renderer did not produce expected output")
    print(target)
if __name__=="__main__":
    p=argparse.ArgumentParser()
    s=p.add_subparsers(dest="cmd",required=True)
    s.add_parser("init"); s.add_parser("demo")
    r=s.add_parser("render"); r.add_argument("manifest"); r.add_argument("--blender",default="blender")
    a=p.parse_args()
    if a.cmd=="init": init()
    elif a.cmd=="demo": demo()
    else: render(a.manifest,a.blender)
