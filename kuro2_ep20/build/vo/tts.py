import json,base64,subprocess,os,time
L=["우리가 진짜 싫어하는 사람, 대부분 가까이 있어요.", "1976년 한 아파트 단지에서, 주민들에게 가장 좋아하는 이웃과 가장 싫어하는 이웃을 물었어요.", "그런데 둘 다, 가까운 곳에 살고 있었죠.", "모르는 사람은, 싫어할 수도 없거든요.", "2007년 또 다른 실험에선, 낯선 사람에 대한 정보를 하나씩 더 알려줬어요.", "그런데 알면 알수록, 호감은 오히려 떨어졌어요.", "나와 다른 점이, 하나씩 눈에 들어오니까요.", "근데 이상하죠. 그 사람의 단점은, 왜 이렇게 선명하게 보일까요?", "헤르만 헤세는 『데미안』에 이렇게 썼어요.", "누군가를 미워한다면, 그 사람 안에 있는 내 모습을 미워하는 거라고.", "말 끊는 버릇, 잘난 척, 눈치 없는 농담.", "유독 거슬리는 그 모습이, 사실 내가 제일 숨기고 싶은 모습일지도 몰라요.", "그래서 누군가를 싫어하려면, 그 사람을 잘 알아야 하고,", "결국은, 나를 잘 알아야 해요.", "지금 떠오르는 그 사람, 당신의 어떤 모습을 닮았나요?"]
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
