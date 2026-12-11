# Funciones para dibujar las rutas y las graficas de resultados

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

# colores de cada dron / nivel y del texto
COLORES = ["#257de0", "#f47230", "#00b894", "#6a4ce2"]
TEXTO = "#191919"
TEXTO2 = "#666666"
REJILLA = "#e6e6e6"


def estilo(ax):
    """Estilo comun de las graficas"""
    for lado in ["top", "right"]:
        ax.spines[lado].set_visible(False)
    for lado in ["left", "bottom"]:
        ax.spines[lado].set_color("#bbbbbb")
    ax.tick_params(colors=TEXTO2, labelsize=9)
    ax.grid(color=REJILLA, linewidth=0.8)
    ax.set_axisbelow(True)


def dibujar_rutas(inst, res, fichero, titulo=None, mostrar_ventanas=False):
    """Dibuja el deposito, los clientes y la ruta de cada dron"""
    pts = inst["puntos"]
    fig, ax = plt.subplots(figsize=(5.5, 5.5))
    estilo(ax)

    # rutas
    for d, ruta in enumerate(res["rutas"] or []):
        if not ruta:
            continue
        xs = [pts[i][0] for i in ruta]
        ys = [pts[i][1] for i in ruta]
        km = sum(inst["dist"][a][b] for a, b in zip(ruta, ruta[1:])) / 10
        ax.plot(xs, ys, "-", color=COLORES[d % len(COLORES)], linewidth=2,
                label=f"Dron {d + 1} ({km:.1f} km)", zorder=2)

    # clientes y deposito
    cx = [p[0] for p in pts[1:]]
    cy = [p[1] for p in pts[1:]]
    ax.scatter(cx, cy, s=60, color="white", edgecolor=TEXTO, linewidth=1.2, zorder=3)
    for i, p in enumerate(pts[1:], start=1):
        etiqueta = str(i)
        if mostrar_ventanas:
            a, b = inst["ventanas"][i]
            etiqueta += f" [{a},{b}]"
        ax.annotate(etiqueta, p, xytext=(5, 5), textcoords="offset points", fontsize=8, color=TEXTO2)
    ax.scatter([pts[0][0]], [pts[0][1]], s=160, marker="s", color=TEXTO, zorder=4, label="Deposito")

    ax.set_xlim(-1, 21)
    ax.set_ylim(-1, 21)
    ax.set_aspect("equal")
    ax.set_xlabel("km", color=TEXTO2)
    ax.set_ylabel("km", color=TEXTO2)
    if titulo:
        ax.set_title(titulo, color=TEXTO, fontsize=11, loc="left")
    ax.legend(fontsize=8, frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.1), ncol=2)
    fig.tight_layout()
    fig.savefig(fichero, dpi=200)
    plt.close(fig)


MARCADORES = ["o", "s", "^", "D"]


def lineas(ax, series, log=False):
    """Dibuja una linea por cada serie. series = {nombre: (xs, ys)}"""
    for k, (nombre, (xs, ys)) in enumerate(series.items()):
        ax.plot(xs, ys, "-", marker=MARCADORES[k % 4], color=COLORES[k % len(COLORES)],
                linewidth=2, markersize=6, markeredgecolor="white", label=nombre)
    if log:
        ax.set_yscale("log")


def grafica_lineas(series, fichero, titulo, xlabel, ylabel, log=False, nota=None):
    """Grafica de lineas con leyenda y una nota abajo"""
    fig, ax = plt.subplots(figsize=(6.5, 4))
    estilo(ax)
    lineas(ax, series, log)
    ax.set_title(titulo, color=TEXTO, fontsize=11, loc="left")
    ax.set_xlabel(xlabel, color=TEXTO2)
    ax.set_ylabel(ylabel, color=TEXTO2)
    ax.legend(fontsize=8, frameon=False)
    if nota:
        fig.text(0.01, 0.01, nota, fontsize=7.5, color=TEXTO2)
    fig.tight_layout(rect=(0, 0.04 if nota else 0, 1, 1))
    fig.savefig(fichero, dpi=200)
    plt.close(fig)
