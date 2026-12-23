import json,base64,subprocess,os,time
L=['인간의 모든 불행은, 방 안에 혼자 조용히 있지 못하는 데서 옵니다.', '철학자 파스칼이 한 말이에요.', '근데 이 말, 지금 우리들 얘깁니다.', '버스 기다리는 3분에도, 엘리베이터 타는 10초에도, 손은 벌써 화면을 켜죠.', '실제로 이런 실험이 있었어요.', '사람들을 빈 방에 15분 동안 혼자 앉혀 뒀어요. 할 수 있는 건, 버튼 하나. 누르면 전기 충격이 와요.', '그런데 남자 셋 중 둘이, 그 버튼을 눌렀어요.', '생각만 하고 있느니, 차라리 아픈 게 낫다는 거예요.', '파스칼은 우리가 바쁜 게, 할 일이 많아서가 아니래요.', '가만히 있으면, 나를 마주쳐야 하니까요.', '내가 지금 행복한지, 이대로 괜찮은지, 그런 질문들이요.', '그래서 사냥도, 도박도, 수다도, 다 그 질문을 피하려는 소음이라고 했어요.', '지금 우리한텐, 그 소음이 손바닥 안에 있죠.', '자기를 마주하는 게, 무의식적으로 두려운 걸지도 몰라요.', '오늘 핸드폰을 내려놓으면, 당신은 어떤 질문을 마주하게 될까요?']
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
