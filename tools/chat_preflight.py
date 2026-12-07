import importlib.util, shutil, json
def report():
    return {"executables":{x:shutil.which(x) for x in ("ffmpeg","ffprobe","blender")},"modules":{x:importlib.util.find_spec(x) is not None for x in ("moderngl","numpy","PIL","trimesh","whisper","faster_whisper")}}
if __name__=="__main__": print(json.dumps(report(),indent=2))
