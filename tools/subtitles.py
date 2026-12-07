"""Convert supplied word timestamps to short readable SRT groups; not ASR."""
import argparse,json,pathlib
def stamp(t):
    ms=round(t*1000); h,ms=divmod(ms,3600000);m,ms=divmod(ms,60000);s,ms=divmod(ms,1000)
    return f"{h:02}:{m:02}:{s:02},{ms:03}"
def groups(words,max_words=3):
    out=[];buf=[]
    for w in words:
        if not 0<=w["start"]<w["end"]: raise ValueError("Invalid timestamp")
        if buf and (len(buf)>=max_words or w["start"]-buf[-1]["end"]>.35 or w["end"]-buf[0]["start"]>2.2):
            out.append(buf);buf=[]
        buf.append(w)
    if buf:out.append(buf)
    return out
def srt(words):
    return "\n\n".join(f"{i}\n{stamp(g[0]['start'])} --> {stamp(g[-1]['end'])}\n"+ " ".join(w["word"].strip() for w in g) for i,g in enumerate(groups(words),1))+"\n"
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("words");p.add_argument("output");a=p.parse_args()
    pathlib.Path(a.output).write_text(srt(json.loads(pathlib.Path(a.words).read_text(encoding="utf-8"))),encoding="utf-8")
