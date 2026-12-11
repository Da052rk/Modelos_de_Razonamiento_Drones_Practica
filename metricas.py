# Resuelve todos los niveles con distintos numeros de clientes y guarda un csv
# Sirve para ver como crece el tiempo con el numero de clientes y con el nivel

import argparse
import csv
import os

import instancias
import modelo

CAMPOS = ["nivel", "n", "semilla", "estado", "tiempo", "objetivo", "cota", "gap",
          "ramas", "conflictos", "variables", "restricciones"]


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--tamanos", type=int, nargs="+", default=[5, 8, 10, 12, 15, 20, 25, 30])
    p.add_argument("--semillas", type=int, default=3)
    p.add_argument("--limite", type=float, default=30)
    p.add_argument("--salida", default="resultados/benchmark.csv")
    a = p.parse_args()

    os.makedirs(os.path.dirname(a.salida), exist_ok=True)
    with open(a.salida, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=CAMPOS)
        w.writeheader()
        for n in a.tamanos:
            for s in range(a.semillas):
                # la misma instancia para los 4 niveles, para comparar
                inst = instancias.generar(n, semilla=s)
                for nivel in range(4):
                    res = modelo.resolver(inst, nivel, a.limite)
                    if res["rutas"]:
                        modelo.comprobar(inst, nivel, res["rutas"])
                    w.writerow({k: res[k] for k in CAMPOS})
                    f.flush()
                    print(f"n={n:2d} semilla={s} nivel={nivel} {res['estado']:9s} "
                          f"{res['tiempo']:6.2f}s obj={res['objetivo']}", flush=True)


if __name__ == "__main__":
    main()
