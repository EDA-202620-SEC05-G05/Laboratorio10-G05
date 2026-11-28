"""
 * Copyright 2020, Departamento de sistemas y Computación
 * Universidad de Los Andes
 *
 *
 * Desarrolado para el curso ISIS1225 - Estructuras de Datos y Algoritmos
 *
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 *
 * This program is distributed in the hope that it will be useful,
 * but WITHOUT ANY WARRANTY; without even the implied warranty of
 * MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
 * GNU General Public License for more details.
 *
 * You should have received a copy of the GNU General Public License
 * along with this program.  If not, see <http://www.gnu.org/licenses/>.
 * Contribución de:
 *
 * Dario Correal
 *
 """


import os
import sys
import threading

from DataStructures.List import single_linked_list as lt
from DataStructures.Stack import stack
from App import logic

"""
La vista se encarga de la interacción con el usuario.
Presenta el menu de opciones  y  por cada seleccion
hace la solicitud al controlador para ejecutar la
operación seleccionada.
"""

# ___________________________________________________
#  Variables
# ___________________________________________________


ROUTE_SIZES = [50, 150, 300, 1000, 2000, 3000, 7000, 10000, 14000]
STOPS_FILENAME = 'bus_stops.csv'
initialStation = None

# ___________________________________________________
#  Menu principal
# ___________________________________________________


def print_menu():
    print("\n")
    print("*******************************************")
    print("Bienvenido")
    print("1- Cargar información de buses de singapur") # Clase 1: Implementar digraph básico
    print("2- Encontrar las paradas más concurridas") # Casa 1: Implementar digraph completo
    print("3- Encontrar una ruta entre dos paradas (DFS)") # Casa 1: Implementar funcionalidad dfs
    print("4- Encontrar una ruta entre dos paradas (BFS)") # Clase 2: Implementar funcionalidad bfs
    print("5- Encontrar la ruta mínima entre dos paradas") # Casa 2: Implementar dijkstra
    print("6- Mostrar en un mapa la ruta mínima entre dos paradas") # Trabajo Complementario: Mostrar ruta con folium
    print("0- Salir")
    print("*******************************************")


def find_in_data(filename):
    """
    Busca el archivo ``filename`` dentro de la carpeta Data (incluyendo sus
    subcarpetas). Retorna su ruta relativa a Data, o None si no existe.
    """
    for folder, _, files in os.walk(logic.data_dir):
        if filename in files:
            full_path = os.path.join(folder, filename)
            relative = os.path.relpath(full_path, logic.data_dir)
            return relative.replace(os.sep, '/')
    return None


def choose_services_file():
    """
    Muestra un menú para escoger el archivo de rutas a cargar.
    Retorna (servicefile, stopsfile) con rutas relativas a la carpeta Data,
    o None si el usuario cancela.
    """
    while True:
        print("\nSeleccione el archivo de rutas que desea cargar:")
        for i, size in enumerate(ROUTE_SIZES, start=1):
            print(f"{i}. bus_routes_{size}.csv")
        print("0. Cancelar")
        selection = input("Opción: ").strip()

        if selection == "0":
            return None
        if not selection.isdigit() or not (1 <= int(selection) <= len(ROUTE_SIZES)):
            print("Opción inválida, intente de nuevo.")
            continue

        size = ROUTE_SIZES[int(selection) - 1]
        wanted = [f"bus_routes_{size}.csv", STOPS_FILENAME]
        found = [find_in_data(name) for name in wanted]

        if None in found:
            print("\nNo se encontró en la carpeta Data:")
            for name, path in zip(wanted, found):
                if path is None:
                    print(f"  - {name}")
            print(f"Carpeta donde se buscó: {os.path.abspath(logic.data_dir)}")
            continue

        return found[0], found[1]


def option_one(cont):
    """
    Pide el archivo de rutas y carga la información.
    Retorna True si se cargó, False si el usuario canceló.
    """
    selection = choose_services_file()
    if selection is None:
        return False
    servicefile, stopsfile = selection

    print("\nCargando información de transporte de singapur ....")
    print(f"Archivo: {servicefile}")
    logic.load_services(cont, servicefile, stopsfile)
    numedges = logic.total_connections(cont)
    numvertex = logic.total_stops(cont)
    print('Numero de vertices: ' + str(numvertex))
    print('Numero de arcos: ' + str(numedges))
    print('El limite de recursion actual: ' + str(sys.getrecursionlimit()))
    return True

def option_two(analyzer):
    print("\n------ OPCIÓN 2 ------")
    print("Las paradas más concurridas son:")
    top = logic.get_most_concurrent_stops(analyzer)
    for i in range(lt.size(top)):
        entry = lt.get_element(top, i)
        print(f"{i + 1}. '{entry['stop']}': {entry['connections']} conexiones")


def print_route(path):
    """Imprime un camino (stack de vértices '<parada>-<bus>') agrupado por bus."""
    current_bus = None
    line = ""
    while not stack.is_empty(path):
        vertex = stack.pop(path)
        stop_code, bus = vertex.split('-', 1)
        if bus != current_bus:
            if line != "":
                print(line)
            if current_bus is None:
                print(f"--- Tomar bus '{bus}' desde '{vertex}' ---")
            else:
                print(f"--- Cambiar a bus '{bus}' en la parada '{stop_code}' ---")
            current_bus = bus
            line = stop_code
        else:
            line += " -> " + stop_code
    if line != "":
        print(line)


def option_three(analyzer):
    print("\n----- OPCIÓN 3 (DFS) ----")
    stop1 = input("Parada inicial: ").strip()
    stop2 = input("Parada destino: ").strip()
    print(f"Parada inicial: '{stop1}'")
    print(f"Parada destino: '{stop2}'\n")
    path = logic.get_route_between_stops_dfs(analyzer, stop1, stop2)
    if path is None:
        print("No existe una ruta entre las dos paradas.")
    else:
        print_route(path)


def option_four(analyzer):
    print("\n----- OPCIÓN 4 (BFS) ----")
    stop1 = input("Parada inicial: ").strip()
    stop2 = input("Parada destino: ").strip()
    print(f"Parada inicial: '{stop1}'")
    print(f"Parada destino: '{stop2}'\n")
    path = logic.get_route_between_stops_bfs(analyzer, stop1, stop2)
    if path is None:
        print("No existe una ruta entre las dos paradas.")
    else:
        print_route(path)

def option_five(analyzer):
    print("\n----- OPCIÓN 5 ----")
    stop1 = input("Origen: ").strip()
    stop2 = input("Destino: ").strip()
    print(f"Origen: '{stop1}'")
    print(f"Destino: '{stop2}'")
    path = logic.get_shortest_route_between_stops(analyzer, stop1, stop2)
    if path is None:
        print("No existe una ruta entre las dos paradas.")
    else:
        print_route(path)

def option_six(cont):
    # (Opcional) TODO: Imprimir los resultados de la opción 6
    ...


"""
Menu principal
"""


def main():
    working = True
    cont = None  # analizador con la información cargada (opción 1)
    while working:
        print_menu()
        inputs = input('Seleccione una opción para continuar\n>').strip()
        if inputs == "" or not inputs[0].isdigit():
            print("Opción inválida.")
            continue
        option = int(inputs[0])

        if option == 1:
            print("\nInicializando....")
            new_cont = logic.new_analyzer()
            if option_one(new_cont):
                cont = new_cont
        elif option == 0:
            working = False
            print("Saliendo...")
        elif 2 <= option <= 6:
            if cont is None:
                print("\nPrimero debe cargar la información (opción 1).")
            elif option == 2:
                option_two(cont)
            elif option == 3:
                option_three(cont)
            elif option == 4:
                option_four(cont)
            elif option == 5:
                option_five(cont)
            else:
                option_six(cont)
        else:
            print("Opción inválida.")
    sys.exit(0)


if __name__ == "__main__":
    threading.stack_size(67108864)  # 64MB stack
    sys.setrecursionlimit(2 ** 20)
    thread = threading.Thread(target=main)
    thread.start()