import math
def validate(d):
    for k in ("width","height","fps"):
        if type(d.get(k)) is not int or d[k]<=0: raise ValueError(k)
    if d["width"]%2 or d["height"]%2: raise ValueError("Even dimensions required")
    duration=d.get("duration",0)
    if not isinstance(duration,(int,float)) or not math.isfinite(duration) or duration<=0: raise ValueError("duration")
    path=d["aircraft"]["path"]
    if len(path)<2 or any(len(p)!=4 or not all(isinstance(v,(int,float)) and math.isfinite(v) for v in p) for p in path): raise ValueError("path")
    if path[0][0]!=0 or path[-1][0]<duration or any(a[0]>=b[0] for a,b in zip(path,path[1:])): raise ValueError("path timing")
    shots=d.get("shots",[])
    if not shots or shots[0]["start"]!=0 or shots[-1]["end"]!=duration: raise ValueError("shot coverage")
    for i,s in enumerate(shots):
        if s["end"]<=s["start"] or s["camera"] not in ("chase","side","front","wide"): raise ValueError("shot")
        if i and shots[i-1]["end"]!=s["start"]: raise ValueError("shot gap")
