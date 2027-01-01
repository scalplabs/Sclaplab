"""Stand-in for ../mocap_retarget.py: her clips need none of the recorded source files, only these helpers."""
import numpy as np
from glbrig import Glb
from scipy.spatial.transform import Rotation as R
FPS = 30
class Rig:
    def __init__(s, g): s.g = g
def rot_between(a, b):
    a = a / np.linalg.norm(a); b = b / np.linalg.norm(b); c = np.cross(a, b); n = np.linalg.norm(c); return R.identity() if n < 1e-9 else R.from_rotvec(c / n * np.arctan2(n, a @ b))
def blinks(*a, **k): raise NotImplementedError
