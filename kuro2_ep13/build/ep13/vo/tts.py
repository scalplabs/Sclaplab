import json,sys,base64,subprocess
def tts(name,voice,text,preset='normal',inten=1.0,tempo=1.0,pitch=0):
    body={"voice_id":voice,"text":text,"model":"ssfm-v30","language":"kor",
          "prompt":{"emotion_type":"preset","emotion_preset":preset,"emotion_intensity":inten},
          "output":{"audio_format":"wav","audio_tempo":tempo,"audio_pitch":pitch,"volume":100,"remove_silence_ms":120}}
    r=subprocess.run(["curl","-s","-X","POST","https://api.typecast.ai/v1/text-to-speech/with-timestamps",
        "-H","Content-Type: application/json","-H","X-API-KEY: dummy","--data-binary",json.dumps(body,ensure_ascii=False)],capture_output=True)
    try: d=json.loads(r.stdout)
    except Exception: print(name,'ERR',r.stdout[:300]);return
    if 'audio' not in d: print(name,'ERR',str(d)[:300]);return
    open(name+'.wav','wb').write(base64.b64decode(d['audio']))
    json.dump({"text":text,"words":d.get('words'),"duration":d.get('audio_duration')},open(name+'.json','w'),ensure_ascii=False)
    print(name,round(d.get('audio_duration',0),2),text)
