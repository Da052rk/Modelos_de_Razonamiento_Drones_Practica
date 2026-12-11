# Genera casos aleatorios del reparto con drones:
# clientes, pesos, distancias, capacidad, bateria y ventanas de tiempo

import math
import random

LADO = 20        # ciudad de 20 x 20 km
ESCALA = 10      # las distancias se guardan en decimas de km (CP-SAT solo usa enteros)
SERVICIO = 3     # tiempo que tarda el dron en dejar el paquete


def distancia(p, q):
    """Distancia en linea recta entre dos puntos (en decimas de km)"""
    return round(ESCALA * math.hypot(p[0] - q[0], p[1] - q[1]))


def generar(n, drones=3, semilla=0, holgura_cap=1.3, holgura_bat=1.1, ancho_vent=0.2, con_ventanas=True):
    """Genera un caso con n clientes.
    holgura_cap: cuanto sobra de capacidad (1.3 = 30% mas de lo necesario)
    holgura_bat: cuanto sobra de bateria (mas bajo = rutas mas cortas)
    ancho_vent: ancho de las ventanas de tiempo (0.2 = 20% de la jornada)
    con_ventanas: False si no hacen falta ventanas
    """
    rnd = random.Random(semilla)
    deposito = (LADO / 2, LADO / 2)
    clientes = [(round(rnd.uniform(0, LADO), 2), round(rnd.uniform(0, LADO), 2)) for _ in range(n)]
    puntos = [deposito] + clientes   # nodo 0 = deposito
    dist = [[distancia(p, q) for q in puntos] for p in puntos]

    pesos = [0] + [rnd.randint(1, 5) for _ in range(n)]   # kg
    capacidad = math.ceil(holgura_cap * sum(pesos) / drones)
    capacidad = max(capacidad, max(pesos))

    # bateria: estimacion aproximada de lo que mide la ruta de cada dron
    # (distancia total aproximada / drones + ida y vuelta al deposito)
    total_est = 0.7124 * math.sqrt(n * LADO * LADO) * ESCALA
    ida_vuelta = 2 * sum(dist[0][1:]) / n
    bateria = round(holgura_bat * (total_est / drones + ida_vuelta))
    bateria = max(bateria, 2 * max(dist[0][1:]) + SERVICIO)   # que llegue al cliente mas lejano

    inst = {
        "n": n, "drones": drones, "semilla": semilla,
        "puntos": puntos, "dist": dist, "pesos": pesos,
        "capacidad": capacidad, "bateria": bateria,
        "ventanas": [(0, bateria)] * (n + 1), "servicio": SERVICIO,
    }
    if con_ventanas:
        anadir_ventanas(inst, ancho_vent, rnd)
    return inst


def anadir_ventanas(inst, ancho_vent, rnd):
    """Crea ventanas de tiempo que siempre tienen solucion:
    busca un reparto valido del nivel 2 y pone cada ventana
    alrededor de la hora a la que ese reparto llega al cliente"""
    import modelo   # se importa aqui porque modelo.py tambien usa este archivo
    while True:
        res = modelo.resolver(inst, 2, limite=10, objetivo=False)
        if res["rutas"]:
            break
        inst["bateria"] = round(inst["bateria"] * 1.1)   # sin solucion: mas bateria

    jornada = inst["bateria"]   # duracion de la jornada
    ancho = max(1, round(ancho_vent * jornada))
    dist = inst["dist"]
    ventanas = [(0, jornada)] * (inst["n"] + 1)
    for ruta in res["rutas"]:
        hora = 0
        for a, b in zip(ruta, ruta[1:]):
            if b == 0:
                break
            hora += dist[a][b]
            # la hora de llegada queda dentro de la ventana
            ini = max(dist[0][b], hora - rnd.randint(0, ancho))
            ventanas[b] = (ini, ini + ancho)
            hora += inst["servicio"]
    inst["ventanas"] = ventanas

if __name__ == "__main__":
    inst = generar(8, semilla=1)
    print("Clientes:", inst["n"], "| drones:", inst["drones"])
    print("Pesos:", inst["pesos"][1:], "| capacidad:", inst["capacidad"])
    print("Bateria:", inst["bateria"], "| ventanas:", inst["ventanas"][1:])
