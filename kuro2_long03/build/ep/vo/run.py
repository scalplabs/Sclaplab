import os,sys
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from lines import L
from tts import tts
todo=[l for l in L if not os.path.exists(l[0]+'.wav')]   # one take only; never regenerate existing lines
with ThreadPoolExecutor(int(os.environ.get("TW","4"))) as ex: list(ex.map(lambda l: tts(*l[:6]), todo))
