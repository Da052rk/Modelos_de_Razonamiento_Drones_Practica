# Modelo CP-SAT del reparto con drones, por niveles
#   nivel 0: 1 dron visita todos los clientes
#   nivel 1: varios drones con capacidad de carga
#   nivel 2: añade baterias (distancia maxima por ruta)
#   nivel 3: añade ventanas de tiempo
# Cada nivel añade restricciones a las del nivel anterior

import argparse
from ortools.sat.python import cp_model

import instancias

NIVELES = {
    0: "1 dron",
    1: "añade varios drones y capacidad",
    2: "añade bateria",
    3: "añade ventanas de tiempo",
}


def crear_modelo(inst, nivel, objetivo=True, simetria=True):
    """Construye el modelo del nivel pedido. Devuelve el modelo y sus variables"""
    n = inst["n"]
    dist = inst["dist"]
    nodos = range(n + 1)          # 0 = deposito
    clientes = range(1, n + 1)
    m = 1 if nivel == 0 else inst["drones"]

    # Declarar el modelo
    modelo = cp_model.CpModel()

    # Crear las variables
    x = {}        # x[d, i, j] = 1 si el dron d vuela de i a j
    visita = {}   # visita[d, i] = 1 si el dron d atiende al cliente i
    usado = {}    # usado[d] = 1 si el dron d sale del deposito

    for d in range(m):
        arcos = []
        usado[d] = modelo.new_bool_var(f"usado_{d}")
        # arco 0->0: el dron no sale del deposito
        arcos.append((0, 0, ~usado[d]))
        for i in clientes:
            visita[d, i] = modelo.new_bool_var(f"visita_{d}_{i}")
            # arco i->i: el dron no pasa por el cliente i
            arcos.append((i, i, ~visita[d, i]))
            modelo.add_implication(visita[d, i], usado[d])
        for i in nodos:
            for j in nodos:
                if i != j:
                    x[d, i, j] = modelo.new_bool_var(f"x_{d}_{i}_{j}")
                    arcos.append((i, j, x[d, i, j]))
        # los arcos elegidos forman una sola ruta que sale y vuelve al deposito
        modelo.add_circuit(arcos)

    # Crear las restricciones
    # cada cliente lo atiende exactamente un dron
    for i in clientes:
        modelo.add_exactly_one(visita[d, i] for d in range(m))

    # nivel 1: capacidad de carga de cada dron
    if nivel >= 1:
        for d in range(m):
            modelo.add(sum(inst["pesos"][i] * visita[d, i] for i in clientes) <= inst["capacidad"])

    # nivel 2: bateria, la distancia de cada ruta no puede pasar de B
    if nivel >= 2:
        for d in range(m):
            modelo.add(sum(dist[i][j] * x[d, i, j] for i in nodos for j in nodos if i != j)
                       <= inst["bateria"])

    # nivel 3: ventanas de tiempo, t[i] = hora de llegada al cliente i
    t = {}
    if nivel >= 3:
        for i in clientes:
            a, b = inst["ventanas"][i]
            t[i] = modelo.new_int_var(a, b, f"t_{i}")
        for d in range(m):
            for i in nodos:
                for j in clientes:
                    if i == j:
                        continue
                    salida = 0 if i == 0 else t[i] + inst["servicio"]
                    # si el dron va de i a j, llega a j despues de salir de i
                    modelo.add(t[j] >= salida + dist[i][j]).only_enforce_if(x[d, i, j])

    # los drones son iguales: se usan en orden y el cliente 1 lo lleva el dron 0
    # asi no se prueban soluciones repetidas que solo cambian el numero del dron
    if simetria and m > 1:
        for d in range(m - 1):
            modelo.add_implication(usado[d + 1], usado[d])
        modelo.add(visita[0, 1] == 1)

    # minimizar la distancia total (sin objetivo solo se busca una solucion valida)
    if objetivo:
        modelo.minimize(sum(dist[i][j] * lit for (d, i, j), lit in x.items()))

    return modelo, {"x": x, "visita": visita, "usado": usado, "t": t, "m": m}


def extraer_rutas(solver, inst, var):
    """Devuelve la ruta de cada dron como lista de nodos"""
    rutas = []
    for d in range(var["m"]):
        if not solver.value(var["usado"][d]):
            rutas.append([])
            continue
        ruta, actual = [0], 0
        while True:
            sig = next(j for j in range(inst["n"] + 1)
                       if j != actual and solver.value(var["x"][d, actual, j]))
            ruta.append(sig)
            if sig == 0:
                break
            actual = sig
        rutas.append(ruta)
    return rutas


def resolver(inst, nivel, limite=30, hilos=2, objetivo=True, simetria=True, semilla_solver=0):
    """Crea y resuelve el modelo. Devuelve un diccionario con las metricas"""
    modelo, var = crear_modelo(inst, nivel, objetivo, simetria)
    proto = modelo.proto

    # Llamar al solver (con limite de tiempo y numero de hilos)
    solver = cp_model.CpSolver()
    solver.parameters.max_time_in_seconds = limite
    solver.parameters.num_workers = hilos
    solver.parameters.random_seed = semilla_solver
    estado = solver.solve(modelo)

    # Recoger la solucion y las metricas
    res = {
        "nivel": nivel,
        "n": inst["n"],
        "semilla": inst["semilla"],
        "estado": solver.status_name(estado),
        "tiempo": solver.wall_time,
        "ramas": solver.num_branches,
        "conflictos": solver.num_conflicts,
        "variables": len(proto.variables),
        "restricciones": len(proto.constraints),
        "objetivo": None, "cota": None, "gap": None, "rutas": None,
    }
    if estado in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        res["rutas"] = extraer_rutas(solver, inst, var)
        if objetivo:
            res["objetivo"] = solver.objective_value
            res["cota"] = solver.best_objective_bound
            if res["objetivo"] > 0:
                res["gap"] = (res["objetivo"] - res["cota"]) / res["objetivo"]
    return res


def comprobar(inst, nivel, rutas):
    """Comprueba que la solucion cumple las restricciones del nivel"""
    n, dist = inst["n"], inst["dist"]
    vistos = sorted(i for r in rutas for i in r if i != 0)
    assert vistos == list(range(1, n + 1)), "algun cliente no se visita o se repite"
    for r in rutas:
        if not r:
            continue
        if nivel >= 1:
            assert sum(inst["pesos"][i] for i in r) <= inst["capacidad"], "capacidad"
        if nivel >= 2:
            assert sum(dist[a][b] for a, b in zip(r, r[1:])) <= inst["bateria"], "bateria"
        if nivel >= 3:
            hora = 0
            for a, b in zip(r, r[1:]):
                if b == 0:
                    break
                hora = max(hora + dist[a][b], inst["ventanas"][b][0])
                assert hora <= inst["ventanas"][b][1], "ventana de tiempo"
                hora += inst["servicio"]
    return True


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Resuelve una instancia del reparto con drones")
    p.add_argument("--nivel", type=int, default=3, choices=[0, 1, 2, 3])
    p.add_argument("--clientes", type=int, default=10)
    p.add_argument("--drones", type=int, default=3)
    p.add_argument("--semilla", type=int, default=0)
    p.add_argument("--limite", type=float, default=30)
    p.add_argument("--dibujar", action="store_true", help="guarda un png con las rutas")
    a = p.parse_args()

    inst = instancias.generar(a.clientes, a.drones, a.semilla)
    res = resolver(inst, a.nivel, a.limite)
    print(f"Nivel {a.nivel} ({NIVELES[a.nivel]}) | {a.clientes} clientes")
    for k in ["estado", "tiempo", "objetivo", "cota", "ramas", "conflictos", "variables", "restricciones"]:
        print(f"  {k:13s}: {res[k]}")
    if res["rutas"]:
        comprobar(inst, a.nivel, res["rutas"])
        for d, r in enumerate(res["rutas"]):
            print(f"  dron {d}: {r}")
        if a.dibujar:
            import visualizar
            visualizar.dibujar_rutas(inst, res, f"rutas_nivel{a.nivel}.png")
