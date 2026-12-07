"""Render independent OpenGL shots, then composite local audio and captions."""
import argparse, hashlib, json, math, pathlib, shutil, subprocess, sys
ROOT=pathlib.Path(__file__).resolve().parents[1]

def run(cmd):subprocess.run([str(x) for x in cmd],check=True)
def probe(path):
    return json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(path)],text=True))
def duration(path):return float(probe(path)['format']['duration'])
def resolve(base,p):return (base/pathlib.Path(p)).resolve()
def digest(path):
    h=hashlib.sha256()
    with open(path,'rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
    return h.hexdigest()
def timecode(t):
    v=round(t*100);return f'{v//360000}:{v//6000%60:02}:{v//100%60:02}.{v%100:02}'
def make_ass(path,caps,w,h,total):
    header=f'''[Script Info]\nScriptType: v4.00+\nPlayResX: {w}\nPlayResY: {h}\nWrapStyle: 2\nScaledBorderAndShadow: yes\n[V4+ Styles]\nFormat: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\nStyle: Main,DejaVu Sans,{round(w*.065)},&H00FFFFFF,&H0000D7FF,&H00000000,&H90000000,-1,0,0,0,100,100,0,0,1,3,1,2,18,18,{round(h*.23)},1\n[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n'''
    lines=[]
    for c in caps:
        a,b=float(c['start']),float(c['end']);words=str(c['text']).upper().split()
        if not (0<=a<b<=total+.1) or not words:raise ValueError('Invalid caption')
        # Strip ASS control characters; highlight last word.
        words=[x.replace('\\','').replace('{','').replace('}','') for x in words]
        text=' '.join(words[:-1])+((' ' if len(words)>1 else '')+r'{\c&H003ED8FF&}'+words[-1])
        lines.append(f'Dialogue: 0,{timecode(a)},{timecode(b)},Main,,0,0,0,,{text}')
    path.write_text(header+'\n'.join(lines)+'\n',encoding='utf-8')
def build(manifest,output,work):
    manifest=pathlib.Path(manifest).resolve();base=manifest.parent;d=json.loads(manifest.read_text(encoding='utf-8'));out=pathlib.Path(output).resolve();work=pathlib.Path(work).resolve();work.mkdir(parents=True,exist_ok=True)
    w,h,fps=[d[k] for k in ('width','height','fps')]
    if any(type(x) is not int or x<=0 for x in (w,h,fps)) or w%2 or h%2 or w*16!=h*9:raise ValueError('Use positive even 9:16 dimensions and integer FPS')
    narration=resolve(base,d['narration']);voice_len=duration(narration);shots=d['shots'];total=sum(float(s['duration']) for s in shots)
    if not shots or any(float(s['duration'])<=0 for s in shots) or abs(total-voice_len)>.15:raise ValueError('Shot durations must match full narration within 0.15 seconds')
    versions={str(p.relative_to(ROOT)):digest(p) for p in (ROOT/'engine/headless.py',ROOT/'engine/rig.py',ROOT/'shaders/chat.vert',ROOT/'shaders/chat.frag')};parts=[];elapsed=0.;last=0
    for i,shot in enumerate(shots):
        elapsed+=float(shot['duration']);end=math.ceil(voice_len*fps) if i==len(shots)-1 else round(elapsed*fps);count=end-last;last=end
        if count<=0:raise ValueError('Shot shorter than one frame')
        model=resolve(base,shot['model']) if shot.get('model') else None
        key=hashlib.sha256(json.dumps([versions,w,h,fps,count,shot,digest(model) if model else None],sort_keys=True).encode()).hexdigest()[:16];part=work/f'shot_{i:04d}_{key}.mp4'
        if not part.exists() or abs(duration(part)-count/fps)>.06:
            tmp=part.with_name(part.stem+'_tmp.mp4');cmd=[sys.executable,ROOT/'engine/headless.py',tmp,'--scene',shot['scene'],'--environment',shot.get('environment','auto'),'--seconds',count/fps,'--width',w,'--height',h,'--fps',fps]
            if model:cmd+=['--model',model]
            run(cmd);tmp.replace(part)
        parts.append(part)
    concat=work/'shots.txt';concat.write_text(''.join(f"file '{p.name}'\n" for p in parts),encoding='utf-8');visual=work/'visual.mp4';run(['ffmpeg','-v','error','-y','-f','concat','-safe','1','-i',concat,'-c','copy',visual])
    captions=d.get('captions',[]);ass=work/'captions.ass';make_ass(ass,captions,w,h,last/fps);cmd=['ffmpeg','-v','error','-y','-i',visual,'-i',narration]
    if d.get('music'):
        cmd+=['-stream_loop','-1','-i',resolve(base,d['music']),'-filter_complex','[1:a]aresample=48000,apad[v];[2:a]aresample=48000,volume=0.10[m];[v][m]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.95[a]','-map','0:v:0','-map','[a]']
    else:cmd+=['-map','0:v:0','-map','1:a:0','-af','aresample=48000,apad']
    # Use a relative ASS filename in a controlled working directory.
    cmd+=['-vf','ass=captions.ass','-c:v','libx264','-preset','veryfast','-crf','19','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-t',str(last/fps),'-movflags','+faststart',out]
    out.parent.mkdir(parents=True,exist_ok=True);subprocess.run([str(x) for x in cmd],cwd=work,check=True)
    info=probe(out);v=next(s for s in info['streams'] if s['codec_type']=='video');a=next(s for s in info['streams'] if s['codec_type']=='audio')
    if v['codec_name']!='h264' or a['codec_name']!='aac' or abs(duration(out)-voice_len)>.15:raise RuntimeError('Output validation failed')
    print(json.dumps({'output':str(out),'duration':duration(out),'frames':v.get('nb_frames'),'fps':v['avg_frame_rate'],'width':v['width'],'height':v['height'],'audio':a['codec_name']},indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('manifest');p.add_argument('output');p.add_argument('--work',required=True);a=p.parse_args();build(a.manifest,a.output,a.work)
