"""Криптоаналіз варіанта 11 та експеримент з помилкою в ключі."""
import json
from collections import Counter
from vigenere import *

ct = open("variant11.txt", encoding="utf-8").read()
res = {"n": len(ct), "I_ct": index_of_coincidence(ct), "I_theor": I_THEOR, "I_rand": I_RANDOM}

# 1. Пошук періоду: r = 1..30 (+ 34 як кратне)
period = []
for r in list(range(1, 31)) + [34, 51]:
    period.append({"r": r, "ic": mean_block_ic(ct, r), "D": d_stat(ct, r)})
res["period"] = period

# 2. Альтернативні кандидати: індекси відповідності кожного блоку
alts = {}
for r in (12, 17, 22, 34):
    alts[r] = [index_of_coincidence(b) for b in blocks(ct, r)]
res["alt_blocks"] = {r: {"min": min(v), "max": max(v), "mean": sum(v) / len(v)} for r, v in alts.items()}

# 3. Відновлення ключа для r = 17
R = 17
rows = []
for i, b in enumerate(blocks(ct, R)):
    cnt = Counter(b).most_common(3)
    k_o = ALPHABET[(IDX[cnt[0][0]] - IDX["о"]) % M]
    k_e = ALPHABET[(IDX[cnt[0][0]] - IDX["е"]) % M]
    k_a = ALPHABET[(IDX[cnt[0][0]] - IDX["а"]) % M]
    scores = sorted(((chi_score(b, k), ALPHABET[k]) for k in range(M)), reverse=True)
    rows.append({
        "i": i, "len": len(b), "top3": [f"{c}({n})" for c, n in cnt],
        "k_o": k_o, "k_e": k_e, "k_a": k_a,
        "best": scores[0][1], "best_score": scores[0][0] / len(b),
        "second": scores[1][1], "second_score": scores[1][0] / len(b),
    })
res["key_rows"] = rows
key_max = "".join(r["k_o"] for r in rows)
key = recover_key(ct, R)
res["key_by_max_o"] = key_max
res["key"] = key
pt = decrypt(ct, key)
res["plaintext"] = pt
res["I_pt"] = index_of_coincidence(pt)
open("variant11_plaintext.txt", "w", encoding="utf-8").write(pt)

# 4. Помилка в одному символі ключа: позиція 5 («ц» → «д»)
pos = 4
bad = key[:pos] + "д" + key[pos + 1:]
pt_bad = decrypt(ct, bad)
diff = [i for i in range(len(pt)) if pt[i] != pt_bad[i]]
shift = (IDX[bad[pos]] - IDX[key[pos]]) % M
res["err"] = {
    "bad_key": bad, "pos": pos, "shift": shift,
    "n_diff": len(diff), "expected": len(range(pos, len(ct), R)),
    "all_periodic": all(i % R == pos for i in diff),
    "fragment_ok": pt[:120], "fragment_bad": pt_bad[:120],
}
json.dump(res, open("results.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)

print("I(ct)=%.5f  I(pt)=%.5f" % (res["I_ct"], res["I_pt"]))
for p in period:
    print("%3d  %.5f  %4d" % (p["r"], p["ic"], p["D"]))
for r, v in res["alt_blocks"].items():
    print("alt", r, {k: round(x, 4) for k, x in v.items()})
for r in rows:
    print(r["i"], r["top3"], r["k_o"], r["k_e"], r["best"], round(r["best_score"], 4), r["second"], round(r["second_score"], 4))
print(key_max, key)
print(res["err"])
