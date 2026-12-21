import json,base64,subprocess
L=[('a','르상티망.'),('b','니체는 이걸, 약자가 강자에게 품는 원한이라고 불렀습니다.'),('c','그럼 우리는, 왜 남을 미워할까요?')]
full=' '.join(t for _,t in L)
for i,(n,t) in enumerate(L):
    pr=L[i-1][1] if i else ''; nx=L[i+1][1] if i+1<len(L) else ''
    body={"voice_id":"tc_6af54d77f4d336c400d1370d","text":t,"model":"ssfm-v30","language":"kor",
      "prompt":{"emotion_type":"smart","previous_text":pr,"next_text":nx},
      "output":{"audio_format":"wav","audio_tempo":1.0,"volume":100,"remove_silence_ms":120}}
    r=subprocess.run(["curl","-s","-X","POST","https://api.typecast.ai/v1/text-to-speech/with-timestamps","-H","Content-Type: application/json","-H","X-API-KEY: dummy","--data-binary",json.dumps(body,ensure_ascii=False)],capture_output=True)
    d=json.loads(r.stdout)
    if 'audio' not in d: print('ERR',str(d)[:300]);continue
    open(n+'.wav','wb').write(base64.b64decode(d['audio']))
    json.dump({"text":t,"words":d.get('words')},open(n+'.json','w'),ensure_ascii=False)
    print(n,d.get('audio_duration'))
