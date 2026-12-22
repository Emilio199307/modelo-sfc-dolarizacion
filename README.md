# Política fiscal redistributiva y dolarización · Modelo stock-flujo consistente (SFC)

¿Bajo qué condiciones una **política fiscal redistributiva** puede sostener al mismo tiempo la demanda, la acumulación de capital, la liquidez empresarial, la sostenibilidad fiscal y la estabilidad externa de una **economía dolarizada** como la ecuatoriana?

La política estudiada grava de forma diferenciada las rentas empresariales y las de los hogares capitalistas, y transfiere recursos a los hogares asalariados. La pregunta subsidiaria es si el aumento de demanda y de utilización de capacidad que genera compensa el efecto de la tributación y de los mayores costos salariales sobre la rentabilidad.

## Autores

- **Emilio Espinosa**
- **Lissette Mosquera**
- **Daniele Perez**

Con el apoyo teórico de **Grace Llerena**.

## El modelo

Una economía sintética stock-flujo consistente, en la tradición de Godley y Lavoie, adaptada a un régimen dolarizado:

- **Seis sectores institucionales:** hogares asalariados, hogares capitalistas, empresas no financieras, sistema monetario-financiero (bancos + BCE), gobierno y resto del mundo.
- **Nueve activos financieros y capital productivo:** depósitos, efectivo emitido por el resto del mundo (Reserva Federal), crédito de inversión y de capital de trabajo, deuda externa privada, deuda pública interna y externa, entre otros.
- **Trece ecuaciones de comportamiento,** con auditoría contable por período: 17 identidades se verifican en cada simulación, con un error máximo de ~10⁻¹¹ en 200 períodos.
- **Diagnóstico de sostenibilidad** con seis condiciones: deuda pública/PIB, cobertura financiera empresarial (ICF), reservas, entre otras.

## Escenarios

| | Escenario |
|---|---|
| E0 | Base |
| E1 | Redistribución balanceada |
| E2 | Redistribución con deuda |
| E3 | Redistribución + salvaguarda arancelaria |
| E4 | Productividad endógena |
| E5 | Estrés de dolarización |
| E6 | Tasa internacional al 8 % |
| E7 | Apalancamiento empresarial alto |
| E8 | Política de gasto actual |

Además: frontera de viabilidad en (τ_E, τ_K), barrido del parámetro de acelerador θ₁, mapas de robustez y, en la **v4**, una **prima de riesgo soberano** endógena.

## Archivos

| Archivo | Qué es |
|---|---|
| `politica_fiscal_redistributiva_dolarizacion_SFC_v4.ipynb` | **Versión vigente:** v3 + prima de riesgo soberano |
| `politica_fiscal_redistributiva_dolarizacion_SFC_v3.ipynb` | Motor de referencia con los 9 escenarios, la frontera y los barridos |
| `modelo-sfc-v3.html` | Dashboard interactivo (se abre en el navegador, sin instalar nada) |
| `manual-modelo-sfc-v3.html` | Manual del modelo |
| `resultados_modelo_sfc_*.xlsx` | Resultados exportados por los notebooks |
| `auditoria_v4/` | Scripts de verificación independiente del motor, salida de la verificación y figuras |

> El dashboard es una herramienta de exploración. Las cifras de referencia son las de los notebooks.

## Cómo ejecutar

```bash
pip install -r requirements.txt
jupyter notebook politica_fiscal_redistributiva_dolarizacion_SFC_v4.ipynb
```

También corre en Google Colab. Para reproducir la verificación independiente:

```bash
python auditoria_v4/verificacion_auditoria.py
```

## Referencias principales

- Godley, W. y Lavoie, M. (2007). *Monetary Economics: An Integrated Approach to Credit, Money, Income, Production and Wealth*. Palgrave Macmillan.
- Caverzasi, E. y Godin, A. (2015). Post-Keynesian stock-flow-consistent modelling: a survey. *Cambridge Journal of Economics*, 39(1).
- Nikiforos, M. y Zezza, G. (2017). Stock-flow consistent macroeconomic models: a survey. *Journal of Economic Surveys*, 31(5).
