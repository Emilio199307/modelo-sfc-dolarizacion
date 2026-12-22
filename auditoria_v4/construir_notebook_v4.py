"""
Construye politica_fiscal_redistributiva_dolarizacion_SFC_v4.ipynb a partir de la v3:
agrega una prima de riesgo soberano sobre la deuda pública (r_Bd y r_Be crecientes con B/Y)
y una sección §17 que re-corre escenarios y pruebas con esa prima.

Con s_B = 0 (valor por defecto) el modelo es idéntico a la v3 y todas sus salidas se reproducen.
"""
import json, os, sys
sys.stdout.reconfigure(encoding="utf-8")
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(RAIZ, "politica_fiscal_redistributiva_dolarizacion_SFC_v3.ipynb")
DST = os.path.join(RAIZ, "politica_fiscal_redistributiva_dolarizacion_SFC_v4.ipynb")

nb = json.load(open(SRC, encoding="utf-8"))
C = nb["cells"]
src = lambda i: "".join(C[i]["source"])
def put(i, s): C[i]["source"] = s.splitlines(keepends=True)
def rep(i, a, b):
    s = src(i); assert a in s, (i, a[:60]); put(i, s.replace(a, b))

# ---- §0 portada
rep(0, "· 9 activos financieros + capital productivo · versión 3",
       "· 8 activos financieros + capital productivo · versión 4 (v3 + prima de riesgo soberano)")
rep(0, "| 16 | Alcances, límites y cómo enunciar resultados |",
       "| 16 | Alcances, límites y cómo enunciar resultados |\n"
       "| **17** | **Prima de riesgo soberano: escenarios y pruebas re-corridos** |")
s0 = src(0)
put(0, s0 + "\n\n---\n\n**Cambios de la versión 4 (12-oct-2026).** (i) Se agrega una prima de riesgo soberano: "
    "$r_{Bd}=r_{rm}+m_{Bd}+s_B\\max(0,\\,b_{t-1}-b^{p})$ y lo mismo para $r_{Be}$. Con $s_B=0$ (valor por defecto) "
    "el modelo es **idéntico a la v3**: §1–§16 reproducen sus cifras. (ii) La §17 re-corre los nueve escenarios, "
    "la recomendación, los barridos de $\\tau_W$ y $\\xi$, la comparación nivel/composición y la frontera por $r_{rm}$ "
    "con $s_B\\in\\{0,\\ 0.05,\\ 0.10,\\ 0.20\\}$. (iii) La exportación se guarda en `resultados_modelo_sfc_v4.xlsx` "
    "para no sobrescribir la v3. (iv) Se corrige el conteo de activos (8 financieros, no 9).")

# ---- §1 tabla de parámetros
rep(4, "| $\\bar b,\\ \\varphi_F$ | 0.40; 0 |",
       "| $s_B,\\ b^{p},\\ k_B$ | 0; 0.25; 0 | **Nuevo (v4).** Prima soberana por punto de $B/Y$ sobre el umbral $b^p$; $k_B$ = traspaso de la prima a la tasa privada | Con $s_B=0$ el modelo es la v3 |\n"
       "| $\\bar b,\\ \\varphi_F$ | 0.40; 0 |")
rep(5, "    b0=0.25, chiG=0.60, psi=0.50,",
       "    b0=0.25, chiG=0.60, psi=0.50,\n"
       "    # prima de riesgo soberano (v4): r_B = r_rm + m_B + sB·max(0, b_{t-1} − bPrem). sB = 0 → v3\n"
       "    sB=0.0, bPrem=0.25, kB=0.0,   # kB: traspaso de la prima al costo del crédito privado")

# ---- §3 ecuación 01
rep(8, "$$l_e=\\frac{L_e}{K},\\quad r_{Le}=r_{rm}+s_{Le}\\,l_e,\\quad r_L=r_{Le}+m_B,\\quad r_{Bd}=r_{rm}+m_{Bd},\\quad r_{Be}=r_{rm}+m_{Be}$$",
       "$$l_e=\\frac{L_e}{K},\\quad r_{Le}=r_{rm}+s_{Le}\\,l_e,\\quad r_L=r_{Le}+m_B$$\n"
       "$$\\pi_B=s_B\\max\\!\\left(0,\\ b_{t-1}-b^{p}\\right),\\qquad r_{Bd}=r_{rm}+m_{Bd}+\\pi_B,\\qquad r_{Be}=r_{rm}+m_{Be}+\\pi_B,\\qquad r_{Le}=r_{rm}+s_{Le}l_e+k_B\\pi_B$$\n"
       "**(v4)** $\\pi_B$ es la prima de riesgo soberano: el costo de la deuda pública sube con el endeudamiento heredado "
       "$b_{t-1}=B_{t-1}/Y_{t-1}$ por encima del umbral $b^p$ (el nivel inicial, 0.25). Es el mecanismo de Izurieta (2002): "
       "financiar déficits en dolarización exige colocar deuda a tasas crecientes. Con $s_B=0$ desaparece y el modelo es la v3.")

# ---- motor: tasas con prima soberana
rep(9, """    o["le"] = S["Le"] / S["K"]
    o["rLe"] = P["rrm"] + P["sLe"] * o["le"]
    o["rL"] = o["rLe"] + P["mB"]
    o["rBd"] = P["rrm"] + P["mBd"]
    o["rBe"] = P["rrm"] + P["mBe"]""",
"""    # prima de riesgo soberano (v4): depende de la deuda heredada, b_{t-1} = B_{t-1}/Y_{t-1}
    o["bLag"] = (S["Bd"] + S["Be"]) / S["Ylag"] if S["Ylag"] > 0 else 0.0
    o["piB"] = P.get("sB", 0.0) * max(0.0, o["bLag"] - P.get("bPrem", 0.25))
    o["le"] = S["Le"] / S["K"]
    # kB = traspaso de la prima soberana a la tasa externa privada (riesgo país); kB = 0 → solo deuda pública
    o["rLe"] = P["rrm"] + P["sLe"] * o["le"] + P.get("kB", 0.0) * o["piB"]
    o["rL"] = o["rLe"] + P["mB"]
    o["rBd"] = P["rrm"] + P["mBd"] + o["piB"]
    o["rBe"] = P["rrm"] + P["mBe"] + o["piB"]""")
rep(9, """    o["bLag"] = (S["Bd"] + S["Be"]) / S["Ylag"] if S["Ylag"] > 0 else 0.0
    o["exceso"]""", """    o["exceso\"]""")

# ---- exportación a archivo nuevo
rep(66, 'archivo = "resultados_modelo_sfc_v3.xlsx"', 'archivo = "resultados_modelo_sfc_v4.xlsx"')

# ---- §17 nuevas celdas
def md(t): return {"cell_type": "markdown", "metadata": {}, "source": t.splitlines(keepends=True)}
def code(t): return {"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [], "source": t.splitlines(keepends=True)}

NUEVAS = [
md(r"""## 17 · Prima de riesgo soberano (v4)

**Por qué.** En la v3 el costo de la deuda pública es exógeno ($r_{Bd}=r_{rm}+m_{Bd}$): un gobierno que se endeuda al 100% del PIB paga lo mismo que uno al 25%. Ese es precisamente el mecanismo que Izurieta (2002, Levy WP 344) identifica como la trampa de la dolarización —el déficit solo se financia colocando bonos a tasas crecientes— y la auditoría (L3) lo señaló como la principal objeción a los escenarios financiados con deuda.

**Especificación.**
$$\pi_B=s_B\max(0,\ b_{t-1}-b^p),\qquad r_{Bd}=r_{rm}+m_{Bd}+\pi_B,\qquad r_{Be}=r_{rm}+m_{Be}+\pi_B$$

- **Umbral $b^p=0.25$** (la deuda inicial): la prima solo aparece si la deuda supera el punto de partida. Como en la base $B/Y$ empieza en 0.23 y baja, **la base y la calibración no cambian** con ningún $s_B$ (se verifica abajo).
- **Rezago:** la prima depende de $b_{t-1}$, conocido al inicio del período, igual que la prima externa privada depende de $L_{e,t-1}/K_{t-1}$. No crea simultaneidad.
- **$s_B$ no está calibrado con datos.** Se reportan cuatro valores como análisis de sensibilidad: con $b=0.40$ (el techo) la prima es 0, 0.75, 1.5 y 3 puntos porcentuales. Calibrarla contra el EMBI de Ecuador queda pendiente.
- La prima se aplica a la deuda interna y externa. **No** se traslada a la tasa privada $r_{Le}$ (no hay canal riesgo soberano → riesgo bancario); es una simplificación a declarar.
- Contablemente no cambia nada: el interés extra sale del gobierno y llega a $H_K$, al SMF o al RoW por las mismas filas de la matriz. La auditoría de 17 identidades lo verifica en cada corrida."""),
code(r"""# 17.1 · La prima no altera la base ni la calibración; la auditoría sigue en 17/17
SB = [0.0, 0.05, 0.10, 0.20]
for sb in SB:
    P = clonP(BASE, {"sB": sb}); rs = simular(P)
    print(f"s_B={sb:.2f} | máx|ΔY| vs base = {max(abs(a['Y']-b['Y']) for a, b in zip(rs, RS_BASE)):.1e} | "
          f"π_B máx = {max(o['piB'] for o in rs):.4f} | auditoría t=1: {sum(p for _, p, _ in auditar(rs[0]))}/17 | "
          f"error máx: {error_maximo(rs):.1e}")"""),
code(r"""# 17.2 · Los nueve escenarios y la recomendación, con y sin prima soberana
ESCS = {"E0 Base": ESC_E0, "E1 Redistribución balanceada": ESC_E1, "E2 Redistribución con deuda": ESC_E2,
        "E3 Redistribución + salvaguarda": ESC_E3, "E4 Productividad endógena": ESC_E4,
        "E5 Estrés de dolarización": ESC_E5, "E6 Tasa internacional al 8%": ESC_E6,
        "E7 Apalancamiento alto": ESC_E7, "E8 Política de gasto actual": ESC_E8,
        "Recomendación": ESC_RECOM}

def corrida_sb(mods, sb):
    P = clonP(BASE, {**mods, "sB": sb}); rs = simular(P); d = diagnosticar(rs, P); z = rs[-1]
    return rs, d, z

filas = []
for nom, m in ESCS.items():
    for sb in SB:
        rs, d, z = corrida_sb(m, sb)
        filas.append(dict(escenario=nom, sB=sb, vive=len(rs), Y=z["Y"], K=z["K"], CW=z["CW"],
                          BY_fin=z["BY"], BY_max=max(o["BY"] for o in rs), rBd_max=max(o["rBd"] for o in rs),
                          ICF_min=min(o["ICF"] for o in rs),
                          techo_t=d["by"] or "nunca", icf_t=d["icf"] or "nunca", cr_t=d["cr"] or "nunca",
                          aud=sum(p for _, p, _ in auditar(rs[0])), estado=d["estado"]))
SOB = pd.DataFrame(filas).set_index(["escenario", "sB"])
display(SOB.round(3))"""),
code(r"""# 17.3 · Vista compacta: estado de cada escenario según s_B
display(SOB["estado"].unstack("sB"))
display(SOB["techo_t"].unstack("sB").rename(columns=lambda c: f"B/Y>40% · s_B={c}"))"""),
code(r"""# 17.4 · Hallazgo 1 (τ_W) y sensibilidad a ξ con prima soberana: período en que se rompe el techo
filas = []
for w in [0.0, 0.02, 0.03, 0.04, 0.045, 5/97]:
    fila = {"τ_W": round(w, 4)}
    for sb in SB:
        rs, d, z = corrida_sb({"tauW": w}, sb)
        fila[f"s_B={sb}"] = f"{'viable' if d['viable'] else 'techo t=' + str(d['by']) if d['by'] else d['estado'][:25]} · B/Y={z['BY']:.2f}"
    filas.append(fila)
display(pd.DataFrame(filas).set_index("τ_W"))

filas = []
for xi in [1.0, 1.2, 1.4]:
    fila = {"ξ (con E1)": xi}
    for sb in SB:
        rs, d, z = corrida_sb({**ESC_E1, "xi": xi}, sb)
        fila[f"s_B={sb}"] = f"techo t={d['by']} · B/Y={z['BY']:.2f} · Y={z['Y']:.1f}" if d["by"] else f"viable · B/Y={z['BY']:.2f}"
    filas.append(fila)
display(pd.DataFrame(filas).set_index("ξ (con E1)"))"""),
code(r"""# 17.5 · Nivel frente a composición con prima soberana (Δ contra la base de cada s_B en t=40)
POL = {"Composición: τ_E 0.325 · τ_K 0.70 · ξ=1": ESC_RECOM,
       "Nivel: Ḡ 11.5": {"Gbar": 11.5}, "Nivel: Ḡ 12": {"Gbar": 12.0}, "Nivel: Ḡ 13": {"Gbar": 13.0},
       "Nivel: τ_W 0.045": {"tauW": 0.045}, "Nivel: τ_W 0.04": {"tauW": 0.04}}
filas = []
for sb in SB:
    _, _, zb = corrida_sb({}, sb)
    for nom, m in POL.items():
        rs, d, z = corrida_sb(m, sb)
        filas.append(dict(sB=sb, política=nom, dY=z["Y"] - zb["Y"], dK=z["K"] - zb["K"], dCW=z["CW"] - zb["CW"],
                          BY_max=max(o["BY"] for o in rs), viable="sí" if d["viable"] else "no", estado=d["estado"]))
NIV = pd.DataFrame(filas).set_index(["sB", "política"])
display(NIV.round(2))"""),
code(r"""# 17.6 · Trayectorias de deuda y tasa soberana en los escenarios financiados con deuda
fig, axs = plt.subplots(2, 3, figsize=(13, 6.4))
for j, (nom, m) in enumerate([("E1", ESC_E1), ("E2", ESC_E2), ("E8", ESC_E8)]):
    for i, sb in enumerate(SB):
        rs, _, _ = corrida_sb(m, sb)
        t = [o["t"] for o in rs]
        axs[0, j].plot(t, [o["BY"] for o in rs], color=PAL[i], label=f"s_B={sb}")
        axs[1, j].plot(t, [100 * o["rBd"] for o in rs], color=PAL[i], label=f"s_B={sb}")
    axs[0, j].axhline(0.40, color="k", ls=":", lw=.8)
    axs[0, j].set_title(f"{nom} · deuda/PIB", fontsize=9.5); axs[1, j].set_title(f"{nom} · r_Bd (%)", fontsize=9.5)
    axs[1, j].set_xlabel("período")
axs[0, 0].legend(frameon=False, fontsize=8)
plt.tight_layout(); plt.show()"""),
code(r"""# 17.6b · Traspaso de la prima al crédito privado (riesgo país): k_B = 0 frente a k_B = 1
# Con k_B = 0 el interés extra de la deuda pública es ingreso de H_K y del SMF y actúa como estímulo
# (efecto ingreso por intereses); con k_B = 1 la prima encarece también el crédito a las empresas.
filas = []
for nom, m in [("E1", ESC_E1), ("E2", ESC_E2), ("E8", ESC_E8), ("τ_W 0.04", {"tauW": 0.04}),
               ("Ḡ 12", {"Gbar": 12.0}), ("Recomendación", ESC_RECOM)]:
    for sb in (0.0, 0.05, 0.10):
        for kb in (0.0, 1.0):
            if sb == 0 and kb == 1:
                continue
            rs, d, z = corrida_sb({**m, "kB": kb}, sb)
            filas.append(dict(escenario=nom, sB=sb, kB=kb, vive=len(rs), Y_t20=rs[min(19, len(rs) - 1)]["Y"],
                              Y_fin=z["Y"], K_fin=z["K"], BY_max=max(o["BY"] for o in rs),
                              ICF_min=min(o["ICF"] for o in rs), techo_t=d["by"] or "nunca",
                              icf_t=d["icf"] or "nunca", estado=d["estado"]))
TRAS = pd.DataFrame(filas).set_index(["escenario", "sB", "kB"])
display(TRAS.round(3))"""),
code(r"""# 17.6c · ¿Por qué la prima sin traspaso eleva el producto? Interés pagado por el gobierno y quién lo recibe (E1)
for sb in (0.0, 0.10):
    rs, _, _ = corrida_sb(ESC_E1, sb)
    for t in (10, 20, 30, 39):
        o = rs[t]
        print(f"s_B={sb:.2f} t={o['t']:2d} | intereses deuda pública={o['intBd'] + o['intBe']:7.2f} "
              f"(internos {o['intBd']:6.2f}: mitad a H_K, mitad al SMF→H_K) | Y_K={o['YK']:7.2f} | C_K={o['CK']:6.2f} | "
              f"DEF={o['DEF']:7.2f} | B/Y={o['BY']:5.2f}")"""),
code(r"""# 17.7 · Frontera (τ_E, τ_K) por tasa internacional, con y sin prima soberana (grilla de control 19×19)
TEc = np.round(np.arange(0, 0.451, 0.025), 4); TKc = np.round(np.arange(0, 0.901, 0.05), 4)
filas = []
for sb in (0.0, 0.10):
    for r_ in (0.04, 0.05, 0.06):
        via = 0; causa = {}
        for te in TEc:
            for tk in TKc:
                P = clonP(BASE, {"tauE": te, "tauK": tk, "rrm": r_, "sB": sb}); rs = simular(P); d = diagnosticar(rs, P)
                if d["viable"]:
                    via += 1
                else:
                    rot = [(v, k) for k, v in d.items() if k in ("gk", "icf", "by", "cr", "phi", "om") and v is not None]
                    k = min(rot)[1] if rot else "colapso"; causa[k] = causa.get(k, 0) + 1
        filas.append(dict(sB=sb, r_rm=r_, viables=via, de=TEc.size * TKc.size, primera_condición_rota=causa))
display(pd.DataFrame(filas).set_index(["sB", "r_rm"]))"""),
code(r"""# 17.8 · Exportación de la §17
with pd.ExcelWriter("resultados_modelo_sfc_v4_prima_soberana.xlsx") as xw:
    SOB.to_excel(xw, sheet_name="escenarios_x_sB")
    NIV.to_excel(xw, sheet_name="nivel_vs_composicion")
    TRAS.to_excel(xw, sheet_name="traspaso_kB")
print("Guardado: resultados_modelo_sfc_v4_prima_soberana.xlsx")"""),
md(r"""## 17.9 · Lectura de los resultados

**1. Lo que no cambia.** La base, E3, E4 y la recomendación ($\tau_E$ 0.325, $\tau_K$ 0.70, $\xi=1$) dan **exactamente** lo mismo con cualquier $s_B$ (17.1–17.2). Su deuda nunca supera el umbral de 0.25, así que nunca pagan prima. Este es el resultado más importante de la sección: **la vía de composición es inmune por construcción al mecanismo de Izurieta**, porque no se financia con deuda.

**2. Lo que empeora: todas las vías de nivel.**
- El techo de deuda se rompe uno a dos períodos antes: E1 en $t$ = 16 → 14; E8 en $t$ = 9 → 8; $\tau_W=0.04$ en $t$ = 31 → 22 (17.3–17.4).
- La deuda deja de converger y explota: en E1 con $s_B=0.10$, $B/Y$ llega a 2.34 frente a 0.75.
- Varios escenarios pasan de «deuda sobre el techo» a **colapso** (sin solución): E2 con $s_B\ge0.10$; E5, E6, E7 y E8 con $s_B\ge0.05$.
- Las rebajas pequeñas siguen siendo viables ($\tau_W=0.045$, $\bar G=11.5$), pero con menos holgura: $B/Y$ máx. de 0.38–0.39 con $s_B=0.20$.

**3. Una advertencia de especificación (17.6b–17.6c).** Si la prima recae solo sobre la deuda pública ($k_B=0$), en los escenarios con deuda el producto **sube** durante un tiempo.

*Por qué:* el interés adicional es ingreso de $H_K$ y del SMF (que lo reparte a $H_K$), y $H_K$ lo consume en parte. En E1 con $s_B=0.10$ el gobierno paga 188.8 de intereses en $t=40$ frente a 11.5 sin prima, y el déficit llega a 175.6. Es una dinámica de Ponzi con efecto ingreso por intereses, conocida en los modelos SFC. **No es una expansión sana y no debe reportarse como tal.**

*Con traspaso ($k_B=1$):* la prima encarece también el crédito privado (riesgo país) y el efecto se invierte. La cobertura de intereses cae bajo 1 en 7–13 períodos y E1, E2 y E8 colapsan antes. Esta especificación es la más cercana a la experiencia de una economía dolarizada, donde el riesgo soberano se traslada al costo del crédito bancario. **Se recomienda reportar $k_B=1$ como caso central y $k_B=0$ como contraste.**

**4. Frontera de composición (17.7).** Con $r_{rm}=0.04$ la frontera no cambia (307/361). Con $r_{rm}=0.05$ baja de 234 a 183 combinaciones viables con $s_B=0.10$, porque aparece la restricción de deuda. Con $r_{rm}=0.06$ sigue en 0.

**Implicación para el artículo.** La prima soberana **refuerza** el contraste nivel/composición: castiga solo a las políticas financiadas con deuda. Pero no cambia la conclusión condicional: el costo del financiamiento externo ($r_{rm}$) sigue cerrando el margen de composición.

**Pendiente:**
- $s_B$ y $k_B$ no están calibrados; se reportan como sensibilidad. Calibrarlos exige datos de EMBI y de tasas activas de Ecuador.
- La frontera de 17.7 usa $k_B=0$.
- El dashboard HTML no tiene esta extensión."""),
]
nb["cells"] = C + NUEVAS
for c in nb["cells"]:
    if c["cell_type"] == "code":
        c["outputs"] = []; c["execution_count"] = None
json.dump(nb, open(DST, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("Escrito:", DST, "· celdas:", len(nb["cells"]))
