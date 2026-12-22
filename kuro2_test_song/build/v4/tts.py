import json,base64,subprocess,os,time
L=['검정치마의 미는 남자. 친구에게 부르는 노래 같지만, 사실은 마약상에게 부르는 노래라는 해석이 있습니다.', '근거는 제목입니다. 미는 남자, 영어로 하면 푸셔맨. 약을 대주는 사람을 뜻하는 은어죠.', '그렇게 보면 노래 속 행동들이 하나로 이어집니다. 약이 떨어질 때쯤이면, 그는 어김없이 민에게 전화를 겁니다.', '연락이 닿지 않으면, 그 집까지 찾아가 창문을 두드리고요.', '문 너머로 민의 발소리가 들리면 마음이 부풀어 오르는 것도, 결국 약을 기다리는 마음일 수 있는 거죠.', '그런데 약이 전부였다면, 민이 없는 하루가 그렇게 길고 지루하진 않았을 겁니다.', '할 것 없는 뉴저지의 조용한 동네에서, 민은 그와 시간을 보내주는 몇 안 되는 사람이었으니까요.', '그래서 이런 고백이 나옵니다. 빈손으로도 만날 수 있었지만, 그런 적은 한 번도 없었다고. 약 없이 찾아갈 이유를, 끝내 찾지 못한 거죠.', '그는 민의 방에 쌓인 온갖 쓰레기를 보며, 그중 제일 크고 오래된 것이 자기 같다고 말합니다. 민 곁에 가장 오래 남은 손님이, 자기였던 겁니다.', '친구였을까요, 마약상이었을까요. 아마 그 사이 어딘가였을 겁니다. 그리고 그는, 내일 또 오겠다고 약속하죠.', '당신에게도, 빈손으로는 한 번도 만나본 적 없는 사람이 있나요?']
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
