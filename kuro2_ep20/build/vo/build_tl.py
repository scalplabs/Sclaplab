import json,subprocess
# gap AFTER each line (s); extra room where the picture needs it
GAP={1:.3,3:.5,4:.7,6:.35,7:.6,8:.5,10:.5,12:.45,13:.15,14:.7}
t=.35;segs=[];parts=[]
for i in range(1,16):
    n=f'vo/p{i:02d}';j=json.load(open(n+'.json'))
    d=float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',n+'.wav'],capture_output=True,text=True).stdout)
    segs.append({'id':i,'start':round(t,3),'end':round(t+d,3),'text':j['text'],'words':[{'w':w['text'],'s':round(t+w['start'],3),'e':round(t+w['end'],3)} for w in (j['words'] or [])]})
    parts.append((n+'.wav',t));t+=d+GAP.get(i,.45)
tot=round(segs[-1]['end']+3.4,2)
json.dump({'segments':segs,'total':tot},open('timeline.json','w'),ensure_ascii=False)
ins=sum([['-i',p] for p,_ in parts],[])
f=''.join(f'[{k}:a]aresample=48000,aformat=channel_layouts=stereo,adelay={int(s*1000)}|{int(s*1000)}[a{k}];' for k,(_,s) in enumerate(parts))
f+=''.join(f'[a{k}]' for k in range(len(parts)))+f'amix=inputs={len(parts)}:normalize=0,apad,atrim=0:{tot}[o]'
subprocess.run(['ffmpeg','-v','error','-y']+ins+['-filter_complex',f,'-map','[o]','-ar','48000','vo/vo.wav'],check=True)
for s in segs:print(s['id'],s['start'],s['end'],s['text'][:22])
print('total',tot)
