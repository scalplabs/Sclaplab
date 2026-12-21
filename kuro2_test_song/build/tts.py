import json,base64,subprocess,os,time
L=['검정치마의 미는 남자. 친구한테 부르는 노래 같지만, 사실 마약상에게 부르는 노래라는 해석이 있습니다.',
'미는 남자는, 약을 대주는 사람을 뜻하는 은어 푸셔맨과 같은 말이거든요.',
'이 해석대로라면, 그는 다 떨어질 때쯤 늘 민에게 전화를 겁니다. 연락이 안 되면, 무작정 그 집 창문을 두드리죠.',
'그리고 민의 발소리가 들리면, 마음이 부풀어 오릅니다.',
'그런데 민이 그냥 약을 파는 사람만은 아니었다고 보는 시선도 있어요. 그가 없으면 하루가 길고, 재미가 없었으니까요.',
'심심한 뉴저지 동네에서, 같이 시간을 보내주던 친구였던 거죠.',
'근데 빈손으로도 만날 수 있었지만, 그런 적은 한 번도 없었다고 고백합니다.',
'민의 방엔 온갖 쓰레기가 쌓여 있는데, 그중에 자기가 제일 크고 오래된 것 같다고 말하죠.',
'친구였을까요, 마약상이었을까요. 그 사이 어딘가에서, 그는 내일 또 오겠다고 약속합니다.',
'당신에게도, 빈손으로는 만나본 적 없는 사람이 있나요?']
json.dump(L,open('lines.json','w'),ensure_ascii=False)
for i,t in enumerate(L):
    n=f'p{i+1:02d}'
    if os.path.exists(n+'.wav'):continue
    body={"voice_id":"tc_654c83085fa2797667b1c590","text":t,"model":"ssfm-v30","language":"kor",
      "prompt":{"emotion_type":"smart","previous_text":L[i-1] if i else '',"next_text":L[i+1] if i+1<len(L) else ''},
      "output":{"audio_format":"wav","audio_tempo":1.0,"audio_pitch":-2,"volume":100,"remove_silence_ms":120}}
    for k in range(4):
        r=subprocess.run(["curl","-s","-m","120","-X","POST","https://api.typecast.ai/v1/text-to-speech/with-timestamps","-H","Content-Type: application/json","-H","X-API-KEY: dummy","--data-binary",json.dumps(body,ensure_ascii=False)],capture_output=True)
        try:d=json.loads(r.stdout)
        except Exception:d={}
        if 'audio' in d:break
        print(n,'retry',str(d)[:120]);time.sleep(15)
    open(n+'.wav','wb').write(base64.b64decode(d['audio']));json.dump({"text":t,"words":d.get('words')},open(n+'.json','w'),ensure_ascii=False)
    print(n,round(d['audio_duration'],2))
