"""Optional offline word alignment via a preinstalled faster-whisper model."""
import argparse,json,pathlib

def transcribe(audio,model,language='pt'):
    from faster_whisper import WhisperModel
    runner=WhisperModel(model,device='cpu',compute_type='int8',local_files_only=True)
    segments,info=runner.transcribe(str(audio),language=language,word_timestamps=True,vad_filter=True)
    return [{'word':w.word.strip(),'start':float(w.start),'end':float(w.end)} for s in segments for w in (s.words or []) if w.end>w.start and w.word.strip()]
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('audio');p.add_argument('output');p.add_argument('--model',required=True);p.add_argument('--language',default='pt');a=p.parse_args();pathlib.Path(a.output).write_text(json.dumps(transcribe(a.audio,a.model,a.language),ensure_ascii=False,indent=2),encoding='utf-8')
