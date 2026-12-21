"""Bandingkan hasil pipeline perbarui.py dengan sel.json yang sudah terbit: apakah penanda (ev) setara?"""
import os, sys, json
import numpy as np
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A = json.load(open(os.path.join(R, "webgis", "sel.json"))); B = json.load(open(sys.argv[1]))
sa, sb = A["sel"], B["sel"]
print("pengamatan lama/baru:", len(A["meta"]["tgl"]), len(B["meta"]["tgl"]), "| sampai", A["meta"]["terakhir_data"], B["meta"]["terakhir_data"])
print("sel sama:", set(sa) == set(sb), len(sa), len(sb))
same = diff = 0; dd = []; kelas_sama = 0; ev_a = ev_b = 0
for k in sa:
    a, b = sa[k], sb[k]
    ev_a += "ev" in a; ev_b += "ev" in b
    if ("ev" in a) and ("ev" in b):
        d = abs((np.datetime64(a["ev"]) - np.datetime64(b["ev"])).astype(int)); dd.append(d); same += d == 0
    elif ("ev" in a) != ("ev" in b): diff += 1
    kelas_sama += a["k"] == b["k"]
dd = np.array(dd)
print(f"sel berevent: lama {ev_a}, baru {ev_b}; berevent hanya di salah satu: {diff}")
print(f"tanggal event identik: {100*same/len(dd):.1f}% | selisih <=6 hari: {100*np.mean(dd<=6):.1f}% | maks {dd.max()} hari")
print(f"kelas sama: {100*kelas_sama/len(sa):.1f}%  (kelas bergeser wajar bila tanggal acuan berbeda)")
