import json
import os
from math import erf, exp, hypot, log, log2, sqrt

W = [1 / log2(i + 2) for i in range(10)]
P = [sum(W[:k]) for k in range(11)]
S2 = sqrt(2)


def sig(x):
    return 1.0 if x > 30 else 0.0 if x < -30 else 1 / (1 + exp(-x))


def cdf(x):
    return 0.5 * (1 + erf(x / S2))


def lpdf(x, m, s):
    z = (x - m) / s
    return -0.5 * z * z - log(s)


def norm_exp(xs):
    m = max(xs)
    es = [exp(x - m) for x in xs]
    s = sum(es)
    return [e / s for e in es]


def med(xs):
    s = sorted(xs)
    n = len(s)
    return s[n // 2] if n & 1 else 0.5 * (s[n // 2 - 1] + s[n // 2])


def ols(ys):
    n = len(ys)
    if n == 1:
        return 0.0, ys[0], ys[0]
    mx = (n - 1) / 2
    my = sum(ys) / n
    b = sum((t - mx) * (y - my) for t, y in enumerate(ys)) / (n * (n * n - 1) / 12)
    return b, my + b * mx, my


def sum30(r):
    r = max(-0.5, min(0.5, r))
    if abs(r) < 1e-6:
        return 30 * (1 + 15.5 * r)
    e = exp(r)
    return e * (exp(30 * r) - 1) / (e - 1)


def regime(games):
    es, el = [], []
    for g in games:
        dv = g.get("daily_visits") or []
        nz = [v for v in dv if v > 0]
        if len(nz) >= 7 and g.get("days_since_release", len(dv)) >= len(dv):
            ys = [log(v) for v in nz]
            st = [ys[t] - ys[t - 1] for t in range(1, len(ys))]
            if max(st) - max(0.0, med(st)) < 1.25:
                (es if g["visits"] >= 25000 else el).append(ols(ys)[0])
    if len(es) >= 8:
        es.sort()
        lo, hi = len(es) // 4, 3 * len(es) // 4
        wd = sum(es[lo:hi]) / (hi - lo)
    else:
        wd = med(es) if es else 0.0
    if len(el) >= 10:
        el.sort(reverse=True)
        t10 = sum(el[:10]) / 10
    else:
        t10 = max(el) if el else 0.15
    if len(es) < 10 or len(el) < 15:
        return wd, t10, (0.0, 0.0, 1.0, 0.0)
    cs = ((-0.026, 0.046), (-0.01, 0.098), (-0.001, 0.147), (0.025, 0.217))
    return wd, t10, tuple(norm_exp([lpdf(wd, a, 0.007) + lpdf(t10, b, 0.016) for a, b in cs]))


def prob(g, wd, t10, rp):
    vis = g["visits"]
    nz = [v for v in (g.get("daily_visits") or []) if v > 0]
    if not nz:
        return 0.0
    ys = [log(v) for v in nz]
    n = len(ys)
    age = g.get("days_since_release", n)
    need = log(max(1.0, 100000 - vis))
    fav = g.get("favorites", 0) / max(1.0, vis)
    ses = max(0.5, g.get("avg_session_min", 10.0))
    zq = 0.48 * (log(max(1e-4, fav)) + 3.08) / 0.61 + 0.52 * (log(ses) - 2.45) / 0.63
    b, lh, my = ols(ys)
    st = [ys[t] - ys[t - 1] for t in range(1, n)]
    spike = n >= 4 and max(st) - max(0.0, med(st)) > 1.25
    if n >= 5:
        if spike:
            pr = 1e-4
        else:
            pers = 0.08 + 0.5 * sig(2.5 * (zq + 0.35))
            mg = max(0.06, wd + 0.8 * (t10 - wd))
            tg = max(0.025, 0.3 * max(0.05, t10 - wd))
            vb = 0.48 / (n * (n * n - 1))
            vl = 0.08 * (2 * n - 1) / (n * (n + 1))
            sv = sqrt(vb)
            hi = age <= 13 and nz[0] > 1500
            pg0, pd0 = (0.02, 0.75) if hi else (0.16, 0.14)
            pg, pf, _ = norm_exp([
                log(pg0) + lpdf(b, mg, hypot(sv, tg)),
                log(1 - pg0 - pd0) + lpdf(b, wd, hypot(sv, 0.008)),
                log(pd0) + lpdf(b, wd - 0.08, hypot(sv, 0.035)),
            ])
            pb, pp = 1 / vb, 1 / (tg * tg)
            bp = (pb * b + pp * mg) / (pb + pp)
            ge = 0.55 * wd - 0.005 + (bp - wd) * pers
            lp = my + bp * (n - 1) / 2 + log(sum30(ge))
            pbg = cdf((lp - need) / sqrt(0.25 + vl + (20 * pers) ** 2 / (pb + pp)))
            rf = min(0.55 * wd, 0.55 * b) - 0.005
            pfd = cdf((lh + log(sum30(rf)) - need) / 0.3) if (b - wd > -0.02 and not hi) else 0.0
            pl = (0.002 * rp[1] + 0.005 * rp[2] + 0.012 * rp[3]) * sig(0.8 * zq)
            pr = pg * pbg + pf * max(pfd, pl)
        pr = max(1e-6, min(1 - 1e-6, pr))
        return sig(0.544 + 0.87 * log(pr / (1 - pr)))
    hd = max(0.0, (nz[0] - 1400) / 500)
    bs = max(-0.5, min(0.5, b)) * (n - 1) / (n + 2)
    ls = my + 0.5 * (n - 1) * bs
    return sig(0.033 + 1.107 * (ls - need) + 6.778 * bs + 15.806 * t10 * sig(2 * zq) + 9.855 * t10 + 0.267 * zq - 1.754 * hd)


def add_p(dp, p):
    a = 1 - p
    dp[18] += dp[17] * p
    for r in range(17, 0, -1):
        dp[r] = dp[r] * a + dp[r - 1] * p
    dp[0] *= a


def select(scored, rp):
    if rp[0] >= 0.5 or not scored or scored[0][0] <= 0:
        return []
    top = scored[:10]
    m = len(top)
    if rp[3] >= 0.99:
        return [g for _, g in top]
    ps = [p for p, _ in top] + [p for p, _ in scored[10:] if p > 1e-4]
    q = [0.0] * 19
    for t in range(2, 5):
        q[t] += rp[1] / 3
    for t in range(4, 9):
        q[t] += rp[2] / 5
    for t in range(11, 19):
        q[t] += rp[3] / 8
    if m == 1:
        q[1] += 1.0
    rest = [1.0] + [0.0] * 18
    for p in ps[m:]:
        add_p(rest, p)
    full = rest[:]
    for p in ps[:m]:
        add_p(full, p)
    if sum(full[t] * q[t] for t in range(1, 19)) < 1e-12:
        q = [0.0] + [1.0] * 18
    ed = [0.0] * (m + 1)
    for i in range(m):
        dp = rest[:]
        for j in range(m):
            if j != i:
                add_p(dp, ps[j])
        pw = ps[i] * W[i]
        for k in range(i + 1, m + 1):
            ed[k] += pw * sum(
                (dp[17] + dp[18] if t == 18 else dp[t - 1]) * q[t] / P[max(k, min(t, 10))]
                for t in range(1, 19)
                if q[t]
            )
    bk = max(range(1, m + 1), key=lambda k: ed[k])
    return [g for _, g in top[:bk]]


def solve(snap):
    games = snap.get("games") or []
    elig = {g["id"] for g in games if isinstance(g.get("id"), str) and g.get("visits", 25000) < 25000}
    if not elig:
        return []
    wd, t10, rp = regime(games)
    sc = sorted(
        [(prob(g, wd, t10, rp), g["id"]) for g in games if isinstance(g.get("id"), str) and g["id"] in elig],
        key=lambda x: (-x[0], x[1]),
    )
    out, seen = [], set()
    for g in select(sc, rp):
        if g in elig and g not in seen and len(out) < 10:
            seen.add(g)
            out.append(g)
    return out


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    for name in sorted(os.listdir(in_dir)):
        if name.endswith(".in"):
            with open(os.path.join(in_dir, name), encoding="utf-8") as f:
                picks = solve(json.load(f))
            with open(os.path.join(out_dir, name[:-3] + ".out"), "w", encoding="utf-8") as f:
                f.write(json.dumps(picks))


if __name__ == "__main__":
    main()
