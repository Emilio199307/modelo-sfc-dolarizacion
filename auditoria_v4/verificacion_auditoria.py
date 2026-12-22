"""
Verificación independiente de la auditoría (12-oct-2026).

Reconstruye el motor del modelo SFC v3 directamente desde las celdas de código
del notebook `politica_fiscal_redistributiva_dolarizacion_SFC_v3.ipynb`
(celdas 3, 5, 7, 9, 11, 13 y 15, sin modificar ninguna ecuación) y ejecuta:

  V1. Calibración y error contable máximo en 200 períodos.
  V2. Monotonía (o no) de la trayectoria base.
  V3. Límite de estabilidad de θ₁ (denominador del multiplicador = 0).
  V4. "Nivel" frente a "composición": expansión por gasto/rebaja de τ_W
      (financiada con deuda) frente a recomposición τ_E/τ_K con ξ = 1.
  V5. Descomposición de la recomendación (τ_E solo, τ_K solo, ξ = 0).
  V6. Robustez de la recomendación frente a θ₁, θ₂, r_rm, L_f0, c_W, c_π.
  V7. Frontera (τ_E, τ_K) para distintos r_rm (grilla 19 × 19).
  V8. Barrido de θ₁ (reproduce la celda 60 del notebook).

Uso (desde la carpeta del proyecto):
    python auditoria_v4/verificacion_auditoria.py
Escribe auditoria_v4/verificacion_resultados.txt y figuras en auditoria_v4/figuras/.
"""
import json, os, sys, io
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NB = os.path.join(RAIZ, "politica_fiscal_redistributiva_dolarizacion_SFC_v3.ipynb")
SAL = os.path.join(RAIZ, "auditoria_v4")

nb = json.load(open(NB, encoding="utf-8"))
codigo = "import matplotlib\nmatplotlib.use('Agg')\n" + "\n\n".join(
    "".join(nb["cells"][i]["source"]) for i in (3, 5, 7, 9, 11, 13, 15))
codigo = codigo.replace("from IPython.display import display, Markdown",
                        "display = lambda *a, **k: None\nMarkdown = lambda x: x")
_stdout = sys.stdout; sys.stdout = io.StringIO()
exec(codigo, globals())
sys.stdout = _stdout

out = []
def p(*a):
    s = " ".join(str(x) for x in a); out.append(s); print(s)

BASE = calibrar(PAR)
RB = simular(BASE, N)
b = RB[-1]

def run(m):
    P = clonP(BASE, m); rs = simular(P); return rs, diagnosticar(rs, P)

def fila(lab, m, ref=None):
    rs, d = run(m); z = rs[-1]; r = ref or b
    p(f"{lab:42s} | per={len(rs):2d} | ΔY={z['Y']-r['Y']:8.2f} | ΔK={z['K']-r['K']:8.2f} | "
      f"ΔC_W={z['CW']-r['CW']:7.2f} | ΔC_K={z['CK']-r['CK']:7.2f} | B/Y máx={max(o['BY'] for o in rs):6.3f} | "
      f"ICF mín={min(o['ICF'] for o in rs):6.3f} | viable={'sí' if d['viable'] else 'no'} | {d['estado']}")
    return rs, d

p("V1 · Calibración")
p(f"  θ₀={BASE['th0']:.6f}  c_vK={BASE['cvK']:.6f}  rᵉ₀={BASE['re0']:.6f}")
p(f"  Error contable máximo, 200 períodos: {error_maximo(simular(BASE, 200)):.2e}")
p(f"  Base t=40: Y={b['Y']:.3f} K={b['K']:.3f} C_W={b['CW']:.3f} C_K={b['CK']:.3f} B/Y={b['BY']:.4f}")

p("\nV2 · Trayectoria base")
Ys = [o["Y"] for o in RB]
tmin = Ys.index(min(Ys)) + 1
p(f"  Y t=1..10: {[round(y, 2) for y in Ys[:10]]}")
p(f"  Mínimo de Y en t={tmin} ({min(Ys):.2f}); Y vuelve a 122 en t="
  f"{next(o['t'] for o in RB[1:] if o['Y'] >= 122)}; u mínima={min(o['u'] for o in RB):.4f}; u(t=40)={b['u']:.4f}")
p(f"  Déficit base negativo (superávit) en todos los períodos: {all(o['DEF'] < 0 for o in RB)}")

p("\nV3 · Límite de estabilidad de θ₁ (Δ = 0)")
pend = BASE["sK"] * (1 - BASE["mI"])
for t in (0, 19, 39):
    p(f"  t={t+1:2d}: Δ={RB[t]['den']:.4f} → θ₁ límite ≈ {BASE['th1'] + RB[t]['den']/pend:.4f}")

p("\nV4 · Nivel frente a composición (desvíos contra la base en t=40)")
fila("Composición: τ_E 0.325 · τ_K 0.70 · ξ=1", {"tauE": 0.325, "tauK": 0.70})
for g in (11.5, 12, 12.5, 13, 15):
    fila(f"Nivel: Ḡ = {g}", {"Gbar": g})
for tw in (0.045, 0.04, 0.03):
    fila(f"Nivel: τ_W = {tw} (sin compensar, deuda)", {"tauW": tw})

p("\nV5 · Descomposición de la recomendación")
for lab, m in [("Solo τ_E 0.325", {"tauE": 0.325}), ("Solo τ_K 0.70", {"tauK": 0.70}),
               ("τ_E 0.325 + τ_K 0.70 con ξ=0", {"tauE": 0.325, "tauK": 0.70, "xi": 0.0}),
               ("Solo τ_K 0.70 con ξ=0", {"tauK": 0.70, "xi": 0.0})]:
    rs, _ = fila(lab, m)
rsE, _ = run({"tauE": 0.325})
p(f"  Transferencia con 'solo τ_E 0.325': TR(t=1)={rsE[0]['TR']:.3f}, TR(t=40)={rsE[-1]['TR']:.3f} (negativa = gravamen implícito a H_W)")

p("\nV6 · Robustez: recomendación contra SU propia base perturbada")
for lab, m in [("θ₁ = 0", {"th1": 0.0}), ("θ₁ = 0.10", {"th1": 0.10}), ("θ₂ = 0.80", {"th2": 0.80}),
               ("r_rm = 0.05", {"rrm": 0.05}), ("r_rm = 0.06", {"rrm": 0.06}), ("L_f0 = 120", {"Lf0": 120}),
               ("c_W = 0.85", {"cw": 0.85}), ("c_π = 0.60", {"cpi": 0.60})]:
    mm = dict(m)
    if "th1" in mm or "th2" in mm:
        mm["th0"] = BASE["gI0"] - mm.get("th1", BASE["th1"]) * BASE["u0"] - mm.get("th2", BASE["th2"]) * BASE["re0"]
    rb, db = run(mm); rr, dr = run({**mm, "tauE": 0.325, "tauK": 0.70})
    p(f"  {lab:12s} | base viable={'sí' if db['viable'] else 'no'} | recomendación viable={'sí' if dr['viable'] else 'no'} | "
      f"ΔK={rr[-1]['K']-rb[-1]['K']:7.2f} | ΔC_W={rr[-1]['CW']-rb[-1]['CW']:6.2f} | ΔY={rr[-1]['Y']-rb[-1]['Y']:6.2f} | {dr['estado']}")

p("\nV7 · Frontera (τ_E, τ_K) según r_rm · grilla τ_E∈[0,0.45] paso 0.025 × τ_K∈[0,0.90] paso 0.05 (361 celdas)")
TE = np.round(np.arange(0, 0.451, 0.025), 4); TK = np.round(np.arange(0, 0.901, 0.05), 4)
FRONT = {}
for r in (0.04, 0.05, 0.06, 0.07, 0.08):
    via = np.zeros((len(TK), len(TE)), bool); causa = {}
    for i, te in enumerate(TE):
        for j, tk in enumerate(TK):
            P = clonP(BASE, {"tauE": te, "tauK": tk, "rrm": r}); rs = simular(P); d = diagnosticar(rs, P)
            via[j, i] = d["viable"]
            if not d["viable"]:
                rot = [(v, k) for k, v in d.items() if k in ("gk", "icf", "by", "cr", "phi", "om") and v is not None]
                k = min(rot)[1] if rot else ("colapso" if not d["completo"] else "otro")
                causa[k] = causa.get(k, 0) + 1
    FRONT[r] = via
    rngE = (TE[via.any(axis=0)].min(), TE[via.any(axis=0)].max()) if via.any() else None
    p(f"  r_rm={r:.2f}: viables {via.sum():3d}/{via.size} | rango τ_E viable {rngE} | primera condición rota en inviables: {causa}")

p("\nV8 · Barrido de θ₁ (ΔK % por τ_E + 0.10; recalibrando θ₀)")
SW = []
for t1 in [0, 0.02, 0.04, 0.06, 0.08, 0.10, 0.12, 0.14, 0.16, 0.17, 0.18]:
    Pb = clonP(BASE, {"th1": t1, "th0": BASE["gI0"] - t1 * BASE["u0"] - BASE["th2"] * BASE["re0"]})
    b_, a_, c_ = simular(Pb), simular(clonP(Pb, {"tauE": Pb["tauE"] + .10})), simular(clonP(Pb, {"tauK": Pb["tauK"] + .10}))
    dE = 100 * (a_[-1]["K"] / b_[-1]["K"] - 1); dK_ = 100 * (c_[-1]["K"] / b_[-1]["K"] - 1)
    SW.append((t1, b_[-1]["mult"], dE, dK_))
    p(f"  θ₁={t1:.2f} | multiplicador t=40={b_[-1]['mult']:6.3f} | ΔK% τ_E+0.10={dE:7.3f} | ΔK% τ_K+0.10={dK_:7.3f}")

open(os.path.join(SAL, "verificacion_resultados.txt"), "w", encoding="utf-8").write("\n".join(out))

# ---------------------------------------------------------------- figuras
import matplotlib.pyplot as plt
plt.rcParams.update({"font.size": 9, "axes.spines.top": False, "axes.spines.right": False})
FIG = os.path.join(SAL, "figuras")

fig, ax = plt.subplots(figsize=(6.4, 3.6))
x = [s[0] for s in SW]
ax.plot(x, [s[2] for s in SW], "o-", color="#8c2f39", label="τ_E + 0.10")
ax.plot(x, [s[3] for s in SW], "s-", color="#2f5d8c", label="τ_K + 0.10")
ax.axhline(0, color="k", lw=.7); ax.axvspan(0.12, 0.18, color="#999", alpha=.15)
ax.text(0.125, -9.5, "multiplicador > 4,4\n(rango no verosímil)", fontsize=7.5)
ax.set_xlabel("θ₁ (sensibilidad de la inversión a la utilización)"); ax.set_ylabel("ΔK en t=40 (% vs. base)")
ax.legend(frameon=False); ax.grid(alpha=.25)
plt.tight_layout(); fig.savefig(os.path.join(FIG, "fig_barrido_theta1.png"), dpi=200); plt.close(fig)

fig, axs = plt.subplots(1, 3, figsize=(10.5, 3.4), sharey=True)
for ax, r in zip(axs, (0.04, 0.05, 0.06)):
    ax.imshow(FRONT[r], origin="lower", aspect="auto", cmap="Greens", vmin=0, vmax=1.3,
              extent=[TE[0] - .0125, TE[-1] + .0125, TK[0] - .025, TK[-1] + .025])
    ax.plot(0.375, 0.0515, "o", mfc="none", mec="#8c2f39", ms=8, mew=1.8)
    ax.plot(0.325, 0.70, "*", color="#8c2f39", ms=10)
    ax.set_title(f"r_rm = {r:.2f} · viables {FRONT[r].sum()}/{FRONT[r].size}", fontsize=9)
    ax.set_xlabel("τ_E")
axs[0].set_ylabel("τ_K")
plt.tight_layout(); fig.savefig(os.path.join(FIG, "fig_frontera_por_rrm.png"), dpi=200); plt.close(fig)
print("\nResultados y figuras escritos en", SAL)
