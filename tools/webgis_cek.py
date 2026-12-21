import os
import json, numpy as np
D = json.load(open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "webgis", "sel.json"))); S = D["sel"]
h = np.array([r["hari"] for r in S.values() if "hari" in r])
print("sel dengan minimum:", len(h), "dari", len(S))
print("persentil hari sejak minimum (5,25,50,75,95):", np.percentile(h, [5,25,50,75,95]).round(0))
print("hist 0-60-120-180-240-300-360-450:", np.histogram(h, [0,60,120,180,240,300,360,450])[0])
nol = [r for r in S.values() if "hari" not in r]
print("tanpa minimum:", len(nol), "| n<8 dalam 120 hari:", sum(r["n120"] < 8 for r in nol))
