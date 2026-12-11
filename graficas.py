# Genera las figuras a partir de los csv de resultados

import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

import instancias
import modelo
import visualizar as vz

DIR = "figuras"
NOMBRES = {k: f"Nivel {k}: {v}" for k, v in modelo.NIVELES.items()}


def series_por_nivel(df, columna, agg="median"):
    """Agrupa por nivel y tamano y devuelve {nombre_nivel: (xs, ys)}"""
    out = {}
    for nivel, g in df.groupby("nivel"):
        s = g.groupby("n")[columna].agg(agg)
        out[NOMBRES[nivel]] = (list(s.index), list(s.values))
    return out


def figuras_benchmark(ruta="resultados/benchmark.csv", limite=30):
    df = pd.read_csv(ruta)
    nota = f"Mediana de 3 casos por punto. Limite de tiempo: {limite} s por ejecucion. 2 nucleos."

    vz.grafica_lineas(series_por_nivel(df, "tiempo"), f"{DIR}/tiempo_vs_clientes.png",
                      "Tiempo de resolucion segun el tamano y el nivel",
                      "Numero de clientes", "Tiempo (s, escala log)", log=True, nota=nota)

    df["optimo"] = (df["estado"] == "OPTIMAL") * 100
    vz.grafica_lineas(series_por_nivel(df, "optimo", "mean"), f"{DIR}/optimos_vs_clientes.png",
                      "Instancias con optimo demostrado antes del limite",
                      "Numero de clientes", "% de instancias", nota=nota)

    vz.grafica_lineas(series_por_nivel(df, "ramas"), f"{DIR}/ramas_vs_clientes.png",
                      "Ramas exploradas en la busqueda",
                      "Numero de clientes", "Ramas (escala log)", log=True, nota=nota)

    df["gap_pct"] = df["gap"].fillna(0) * 100
    vz.grafica_lineas(series_por_nivel(df, "gap_pct", "mean"), f"{DIR}/gap_vs_clientes.png",
                      "Distancia entre la mejor solucion y la cota inferior",
                      "Numero de clientes", "Gap medio (%)", nota=nota)

    # tamano del modelo: variables y restricciones en dos graficas
    fig, axs = plt.subplots(1, 2, figsize=(9, 3.8))
    for ax, col, tit in [(axs[0], "variables", "Variables"), (axs[1], "restricciones", "Restricciones")]:
        vz.estilo(ax)
        vz.lineas(ax, series_por_nivel(df, col))
        ax.set_title(tit, color=vz.TEXTO, fontsize=10, loc="left")
        ax.set_xlabel("Numero de clientes", color=vz.TEXTO2)
    axs[1].legend(fontsize=8, frameon=False)
    fig.suptitle("Tamano de la base de conocimiento (modelo CP-SAT)", x=0.01, ha="left",
                 color=vz.TEXTO, fontsize=11)
    fig.tight_layout()
    fig.savefig(f"{DIR}/tamano_modelo.png", dpi=200)
    plt.close(fig)

    # tabla resumen
    tabla = df.groupby(["nivel", "n"]).agg(
        tiempo_mediana=("tiempo", "median"), optimo_pct=("optimo", "mean"),
        gap_medio_pct=("gap_pct", "mean"), variables=("variables", "median"),
        restricciones=("restricciones", "median"), ramas_mediana=("ramas", "median"),
        objetivo_medio=("objetivo", "mean")).round(2)
    tabla.to_csv("resultados/resumen.csv")
    print(tabla.to_string())


def figura_ajuste(ruta="resultados/ajuste.csv"):
    df = pd.read_csv(ruta)
    df["factible"] = df["estado"].isin(["OPTIMAL", "FEASIBLE"]) * 100
    g = df.groupby("factor").agg(factible=("factible", "mean"),
                                 tiempo=("tiempo", "median"), ramas=("ramas", "median"))

    fig, axs = plt.subplots(2, 1, figsize=(6.5, 5.2), sharex=True)
    for ax in axs:
        vz.estilo(ax)
    axs[0].plot(g.index, g["factible"], "-o", color=vz.COLORES[0], linewidth=2, markersize=5,
                markeredgecolor="white")
    axs[0].set_ylabel("% con solucion", color=vz.TEXTO2)
    axs[0].set_title("Bateria ajustada: probabilidad de solucion y esfuerzo", color=vz.TEXTO,
                     fontsize=11, loc="left")
    axs[1].plot(g.index, g["ramas"], "-o", color=vz.COLORES[1], linewidth=2, markersize=5,
                markeredgecolor="white")
    axs[1].set_ylabel("Ramas (mediana)", color=vz.TEXTO2)
    axs[1].set_xlabel("Bateria / bateria de referencia (mas a la derecha = mas holgura)",
                      color=vz.TEXTO2)
    # marcar el pico de esfuerzo
    pico = g["ramas"].idxmax()
    for ax in axs:
        ax.axvline(pico, color="#999999", linestyle="--", linewidth=1)
    axs[1].annotate("pico de dificultad", (pico, g["ramas"].max()), xytext=(8, -4),
                    textcoords="offset points", fontsize=8, color=vz.TEXTO2)
    n_sem = df["semilla"].nunique()
    fig.text(0.01, 0.01, f"Nivel 2 sin objetivo, 14 clientes, {n_sem} casos, 1 hilo.",
             fontsize=7.5, color=vz.TEXTO2)
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    fig.savefig(f"{DIR}/transicion_fase.png", dpi=200)
    plt.close(fig)
    print(g.round(3).to_string())


def mapas_niveles(n=10, semilla=0):
    """Resuelve la misma instancia en los 4 niveles y dibuja las rutas"""
    inst = instancias.generar(n, semilla=semilla)
    for nivel in range(4):
        res = modelo.resolver(inst, nivel, 30)
        modelo.comprobar(inst, nivel, res["rutas"])
        km = res["objetivo"] / 10
        vz.dibujar_rutas(inst, res, f"{DIR}/rutas_nivel{nivel}.png",
                         titulo=f"Nivel {nivel}: {modelo.NIVELES[nivel]}  ({km:.1f} km en total)",
                         mostrar_ventanas=(nivel == 3))


if __name__ == "__main__":
    os.makedirs(DIR, exist_ok=True)
    mapas_niveles()
    if os.path.exists("resultados/ajuste.csv"):
        figura_ajuste()
    if os.path.exists("resultados/benchmark.csv"):
        figuras_benchmark()
