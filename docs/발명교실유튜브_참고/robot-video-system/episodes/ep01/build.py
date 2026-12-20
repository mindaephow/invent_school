import json, subprocess, os, textwrap
BASE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.dirname(BASE)
clips=[f"{ROOT}/clips/media-generation-scene{i}-"+n for i,n in [(1,"vacation-0-25e12152-946a-48dd-baef-3988eccdb96e.mp4"),(2,"not-moving-0-f4a4c126-a849-4fea-9d04-187bca3f76fc.mp4"),(3,"puoo-brain-power-0-03104c21-05e6-45e8-bd23-ea8b9d4066c1.mp4"),(4,"motors-gears-0-53426d58-9eb6-489c-800a-c2450260ddf6.mp4"),(5,"rebuild-together-0-63e7b049-6493-4204-884b-fba0df03209f.mp4"),(6,"robot-moves-quiz-0-b95a823b-4084-4a17-8751-6949467c7e13.mp4")]]
def dur(p): return float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",p]))
def ts(s):
 h=int(s//3600); m=int(s%3600//60); sec=s%60
 return f"{h}:{m:02d}:{sec:05.2f}"
D=json.load(open(f"{BASE}/dialogue.json"))
for lang in ["ko","en"]:
 scenes=D[lang]; events=[]; srt=[]; n=1
 for i,scene in enumerate(scenes):
  ad=dur(f"{BASE}/audio/{lang}-scene{i+1}.mp3")
  eff=min(ad,28.4); start=i*30+0.8
  weights=[max(len(t),8) for _,t in scene]; total=sum(weights); cur=start
  for (sp,text),w in zip(scene,weights):
   d=eff*w/total; end=cur+d
   label={"푸우쌤":"푸우쌤","친구":"부품 친구","악당":"고장 악당","Teacher":"Teacher Puoo","Friend":"Part Friend","Villain":"Glitch Villain"}[sp]
   wrapped="\\N".join(textwrap.wrap(f"{label}: {text}", width=34 if lang=="ko" else 52))
   events.append(f"Dialogue: 0,{ts(cur)},{ts(end)},Sub,,0,0,0,,{wrapped}")
   def srt_ts(s):
    h=int(s//3600);m=int(s%3600//60);sec=int(s%60);ms=int((s-int(s))*1000);return f"{h:02d}:{m:02d}:{sec:02d},{ms:03d}"
   srt.append(f"{n}\n{srt_ts(cur)} --> {srt_ts(end)}\n{label}: {text}\n"); n+=1; cur=end
 ass=f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1280
PlayResY: 720
WrapStyle: 0
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Sub,Noto Sans CJK KR,34,&H00FFFFFF,&H000000FF,&H00000000,&HAA000000,-1,0,0,0,100,100,0,0,3,2,1,2,300,40,28,1
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""+"\n".join(events)+"\n"
 open(f"{BASE}/subtitles-{lang}.ass","w").write(ass)
 open(f"{BASE}/subtitles-{lang}.srt","w").write("\n".join(srt))
 # ffmpeg
 inputs=[]
 for c in clips: inputs+=["-i",c]
 inputs+=["-loop","1","-t","180","-i",f"{BASE}/puoo-presenter.png"]
 for i in range(6): inputs+=["-i",f"{BASE}/audio/{lang}-scene{i+1}.mp3"]
 inputs+=["-i",f"{BASE}/audio/music.mp3"]
 fc=[]
 for i in range(6): fc.append(f"[{i}:v]scale=1280:720,fps=30,setsar=1[v{i}]")
 fc.append("".join(f"[v{i}]" for i in range(6))+"concat=n=6:v=1:a=0[base]")
 fc.append("[6:v]scale=-1:330[puoo]")
 badge="푸우쌤" if lang=="ko" else "Teacher Puoo"
 fc.append(f"[base][puoo]overlay=18:720-330-52+6*sin(2*PI*t/2.4)[withpuoo]")
 fc.append(f"[withpuoo]drawbox=x=42:y=642:w=190:h=44:color=0x123a6d@0.92:t=fill,drawtext=fontfile=/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc:text='{badge}':fontsize=27:fontcolor=white:x=42+(190-text_w)/2:y=650,subtitles={BASE}/subtitles-{lang}.ass[vout]")
 alabels=[]
 for i in range(6):
  ad=dur(f"{BASE}/audio/{lang}-scene{i+1}.mp3"); tempo=max(1.0,ad/28.4)
  fc.append(f"[{7+i}:a]atempo={tempo:.4f},adelay={int((i*30+0.8)*1000)}|{int((i*30+0.8)*1000)},volume=1.0[a{i}]"); alabels.append(f"[a{i}]")
 fc.append("[13:a]atrim=0:180,volume=0.10,afade=t=out:st=176:d=4[music]")
 fc.append("".join(alabels)+"[music]amix=inputs=7:duration=longest:normalize=0,alimiter=limit=0.95[aout]")
 out=f"{ROOT}/robot-theory-episode1-{'korean' if lang=='ko' else 'english'}.mp4"
 cmd=["ffmpeg","-y",*inputs,"-filter_complex",";".join(fc),"-map","[vout]","-map","[aout]","-t","180","-c:v","libx264","-preset","medium","-crf","20","-pix_fmt","yuv420p","-c:a","aac","-b:a","160k","-movflags","+faststart",out]
 print(" ".join(cmd)); subprocess.run(cmd,check=True); print(out,dur(out))
