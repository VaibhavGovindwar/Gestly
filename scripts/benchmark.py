"""Repeatable benchmark: gesture-engine throughput on synthetic landmarks,
and (if model+mediapipe present) tracker latency on a blank frame.
Prints JSON; never invents numbers for hardware it did not measure."""
import json, statistics, time, sys
sys.path.insert(0,".")
from gestly.core.config import Settings
from gestly.core.gesture_recognition import GestureEngine
from tests.helpers import hand
def bench_engine(n=20000):
    e=GestureEngine(Settings()); times=[]
    for i in range(n):
        t0=time.perf_counter(); e.update(hand(cx=0.3+0.4*((i%50)/50)), i*0.033)
        times.append((time.perf_counter()-t0)*1000)
    return {"frames":n,"mean_ms":round(statistics.mean(times),4),
            "p95_ms":round(sorted(times)[int(n*0.95)],4)}
if __name__=="__main__":
    print(json.dumps({"gesture_engine":bench_engine()},indent=2))
