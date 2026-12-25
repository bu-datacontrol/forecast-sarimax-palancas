"""Genera index.html (raíz del repo) desde dashboard/datos_modelo.json.

datos_modelo.json lo exporta la última celda del notebook (sección 11): coeficientes, forecast base,
1.000 trayectorias Monte Carlo y backtesting. Uso, desde la raíz del repo:

    python dashboard/build_dashboard.py
"""
import json
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
D = json.loads((RAIZ / "dashboard/datos_modelo.json").read_text(encoding="utf-8"))

# Controles de integridad: el tablero debe reproducir exactamente los totales del notebook
V = ["marketing", "promo", "precio", "imacec"]
H = len(D["fc_fecha"])
assert len(D["pred_base"]) == H and len(D["sims"]) == H and all(len(f) == len(D["sims"][0]) for f in D["sims"])
assert abs(sum(D["pred_base"]) - D["control"]["total_base"]) < 1e-3


def total(mkt=0.0, promo=None):
    promo = promo if promo is not None else D["X_base"]["promo"]
    return sum(b + D["beta"]["marketing"] * D["X_base"]["marketing"][t] * mkt
               + D["beta"]["promo"] * (promo[t] - D["X_base"]["promo"][t]) for t, b in enumerate(D["pred_base"]))


promo_agr = [1 if f in D["meses_extra_agr"] else p for f, p in zip(D["fc_fecha"], D["X_base"]["promo"])]
assert abs(total(-0.10, [0] * H) - D["control"]["total_cons"]) < 0.01, "escenario conservador no coincide"
assert abs(total(0.20, promo_agr) - D["control"]["total_agr"]) < 0.01, "escenario agresivo no coincide"

D["nota"] = ("Datos sintéticos con efectos conocidos · modelo " + D["modelo"] + " · el escenario se calcula como "
             "forecast base + Σ coeficiente × cambio en la variable, que en una regresión con errores ARIMA es exacto "
             "(verificado contra statsmodels en el notebook) · código en "
             '<a href="https://github.com/bu-datacontrol/forecast-sarimax-palancas">github.com/bu-datacontrol/forecast-sarimax-palancas</a>.')
html = (RAIZ / "dashboard/plantilla.html").read_text(encoding="utf-8")
assert "/*__DATA__*/null" in html
html = html.replace("/*__DATA__*/null", json.dumps(D, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/"))
(RAIZ / "index.html").write_text(html, encoding="utf-8")
print(f"index.html generado ({len(html) / 1024:.0f} KB) · totales conservador/base/agresivo verificados")
