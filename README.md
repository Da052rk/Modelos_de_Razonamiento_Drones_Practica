# Planificacion de rutas de drones con CP-SAT

Proyecto de Modelos de Razonamiento (Master en IA, UPM).

Se trata de medir el rendimiento de CP-SAT, el solver de restricciones de Google OR-Tools, en la
planificacion de rutas de drones para el reparto de paquetes en una ciudad. El problema se
representa como un grafo (deposito y clientes) y se modela con variables y restricciones.
Se han creado 4 niveles y en cada uno se anaden mas restricciones, para ver como cambia el
tiempo de resolucion al crecer el numero de clientes y el numero de restricciones.

| Nivel | Que se anade |
|---|---|
| 0 | Un solo dron visita a todos los clientes y vuelve al deposito |
| 1 | Varios drones, cada cliente lo atiende un dron y cada dron tiene una capacidad de carga |
| 2 | Bateria: distancia maxima de la ruta de cada dron |
| 3 | Ventanas de tiempo: cada cliente tiene una franja horaria para recibir el paquete |

## Herramientas necesarias

- Python 3
- OR-Tools (CP-SAT), matplotlib y pandas:

```
pip install ortools matplotlib pandas
```

## Archivos

- **`instancias.py`**: genera casos aleatorios de la ciudad: posicion de los clientes, distancias,
  pesos de los paquetes, capacidad, bateria y ventanas de tiempo. Con la misma semilla
  siempre se genera el mismo caso.
- **`modelo.py`**: crea el modelo de CP-SAT del nivel elegido (variables, restricciones y objetivo),
  lo resuelve y devuelve las rutas de cada dron y las metricas (tiempo, ramas, conflictos,
  tamano del modelo...). Tambien comprueba que la solucion cumple las restricciones.
- **`metricas.py`**: a diferencia de `modelo.py`, que resuelve un solo caso, genera muchas pruebas:
  todos los niveles con distintos numeros de clientes (de 5 a 30) y varias semillas.
  Guarda los resultados en un csv.
- **`ajuste.py`**: experimento sobre el nivel 2 que va bajando la bateria de sobrada a imposible
  y mide cuanto le cuesta al solver decidir si hay solucion.
- **`visualizar.py`**: funciones para dibujar el mapa con las rutas de los drones y las graficas.
- **`graficas.py`**: lee los csv de resultados y genera las figuras de la carpeta `figuras/`.
## Como ejecutarlo

```
python modelo.py --nivel 3 --clientes 10 --dibujar   # resuelve un caso y dibuja las rutas
python metricas.py                                   # pruebas de todos los niveles (unos 20 min)
python ajuste.py                                     # experimento de la bateria (unos 5 min)
python graficas.py                                   # genera las figuras
```
