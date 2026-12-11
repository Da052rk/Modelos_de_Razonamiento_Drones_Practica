# Experimento: se baja la bateria poco a poco (de sobrada a imposible)
# y se mide cuanto le cuesta al solver encontrar una solucion (nivel 2, sin objetivo)
# Se espera: facil -> dificil -> facil

import argparse
import csv
import os

import instancias
import modelo

FACTORES = [round(0.4 + 0.05 * k, 2) for k in range(23)]   # 0.40 ... 1.50


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--clientes", type=int, default=14)
    p.add_argument("--semillas", type=int, default=10)
    p.add_argument("--limite", type=float, default=60)
    p.add_argument("--salida", default="resultados/ajuste.csv")
    a = p.parse_args()

    os.makedirs(os.path.dirname(a.salida), exist_ok=True)
    with open(a.salida, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["semilla", "factor", "bateria", "estado",
                                          "tiempo", "ramas", "conflictos"])
        w.writeheader()
        for s in range(a.semillas):
            inst = instancias.generar(a.clientes, semilla=s, con_ventanas=False)
            base = inst["bateria"]
            for fac in FACTORES:
                inst["bateria"] = round(base * fac)
                # 1 hilo para que las ejecuciones se puedan comparar
                res = modelo.resolver(inst, 2, a.limite, hilos=1, objetivo=False)
                w.writerow({"semilla": s, "factor": fac, "bateria": inst["bateria"],
                            "estado": res["estado"], "tiempo": res["tiempo"],
                            "ramas": res["ramas"], "conflictos": res["conflictos"]})
                f.flush()
            print("semilla", s, "terminada", flush=True)


if __name__ == "__main__":
    main()
