"""Частина 1: шифрування власного тексту ключами різної довжини."""
import json
from vigenere import *

pt = clean(open("my_text.txt", encoding="utf-8").read())
open("my_text_clean.txt", "w", encoding="utf-8").write(pt)
keys = ["да", "кот", "мост", "башня", "криптоаналитика"]
rows = [{"key": "—", "r": 0, "ic": index_of_coincidence(pt)}]
for k in keys:
    c = encrypt(pt, k)
    assert decrypt(c, k) == pt
    open(f"my_cipher_r{len(k)}.txt", "w", encoding="utf-8").write(c)
    rows.append({"key": k, "r": len(k), "ic": index_of_coincidence(c), "sample": c[:60]})
# теоретичні значення I_r = (1/r)·I + (1 − 1/r)·1/m
for row in rows:
    r = row["r"] or 1
    row["ic_theor"] = I_THEOR / r + (1 - 1 / r) / M
json.dump({"len": len(pt), "bytes_cp1251": len(pt), "rows": rows}, open("own_results.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(pt))
for r in rows: print(r["key"], r["r"], "%.5f %.5f" % (r["ic"], r["ic_theor"]))
