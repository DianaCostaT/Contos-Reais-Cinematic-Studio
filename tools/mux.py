import argparse,subprocess
p=argparse.ArgumentParser(); p.add_argument("video"); p.add_argument("narration"); p.add_argument("output"); a=p.parse_args()
subprocess.run(["ffmpeg","-n","-i",a.video,"-i",a.narration,"-map","0:v:0","-map","1:a:0","-c:v","copy","-c:a","aac","-b:a","192k","-movflags","+faststart","-shortest",a.output],check=True)
