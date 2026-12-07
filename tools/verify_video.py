import argparse,json,subprocess
def verify(path,expected=None):
    p=subprocess.run(["ffprobe","-v","error","-show_streams","-show_format","-of","json",path],capture_output=True,text=True,check=True)
    d=json.loads(p.stdout);v=next(s for s in d["streams"] if s["codec_type"]=="video");a=next(s for s in d["streams"] if s["codec_type"]=="audio")
    duration=float(d["format"]["duration"])
    if expected is not None and abs(duration-expected)>.25:raise ValueError("Duration mismatch")
    if v["codec_name"]!="h264" or a["codec_name"]!="aac":raise ValueError("Unexpected codec")
    if abs(v["width"]/v["height"]-9/16)>.01:raise ValueError("Not vertical 9:16")
    return {"duration":duration,"width":v["width"],"height":v["height"],"fps":v["avg_frame_rate"],"audio":a["codec_name"]}
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("video");p.add_argument("--duration",type=float);a=p.parse_args();print(json.dumps(verify(a.video,a.duration),indent=2))
