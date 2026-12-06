# Алгоритмы работы с графами

В задачах 1–3 граф задан списком смежности, в задаче 4 — матрицей смежности. На скриншоте показан запуск программы для графов из задания.

## Решения

1. **Обход в глубину (DFS).** Рекурсивно переходим к каждому непройденному соседу. Порядок обхода: **1, 2, 3, 4, 6, 5**.
2. **Обход в ширину (BFS).** Помечаем вершину при добавлении в очередь. Порядок обхода: **1, 2, 4, 3, 6, 5**. По предшественникам восстанавливаем кратчайшую цепь **1 → 4 → 6** длиной **2 ребра**.
3. **Проверка существования цепи.** Запускаем DFS из вершины 1 и сохраняем предшественников. Вершина 6 достижима. Восстановленная цепь **1 → 2 → 3 → 4 → 6** имеет длину **4 ребра**.
4. **Кратчайшие пути между всеми парами.** Алгоритм Флойда — Уоршелла улучшает расстояние между вершинами через промежуточную вершину. Кратчайший путь **1 → 3 → 5** имеет длину **2 ребра**. На диагонали итоговой матрицы стоят двойки, поскольку по условию исходные нули заменены на 999 и для каждой вершины кратчайший возврат занимает два шага.

## Результат запуска

![Вывод программы graphs.py для четырёх задач](figure-01.png)

## Входные данные и запуск

Команда `python3 graphs.py` запускает все четыре задачи на графах из задания. Чтобы ввести свой граф, указывают номер задачи и флаг `--input`, например `python3 graphs.py 2 --input`.

- В первой строке вводится число вершин. В задачах 1–3 следующие строки содержат номера соседей каждой вершины через пробел. Для вершины без соседей оставляют пустую строку.
- В задаче 4 после числа вершин вводится квадратная матрица из нулей и единиц. В задачах 2–4 на последней строке задают начало и конец пути через пробел.
- В DFS и BFS массив предшественников изначально заполнен нулями. При первом посещении вершины в него записывается её предшественник. Чтобы восстановить цепь, программа идёт по этим записям от конца к началу и разворачивает результат. Для полного обхода после завершения очередного обхода выбирается вершина с наименьшим номером среди непройденных.
- В задаче 4 программа хранит первый шаг для каждой пары вершин и обновляет его при улучшении расстояния. Значение 999 означает, что путь не найден.

## Исходный код

```python
import argparse
from collections import deque
import sys


UNREACHABLE = 999

GRAPH = [
    [],
    [2, 4],
    [1, 3],
    [2, 4, 5],
    [1, 3, 6],
    [3, 6],
    [4, 5],
]

MATRIX = [
    [0, 1, 1, 0, 0],
    [1, 0, 0, 1, 0],
    [1, 0, 0, 1, 1],
    [0, 1, 1, 0, 1],
    [0, 0, 1, 1, 0],
]


def dfs(graph, vertex, predecessor, order):
    order.append(vertex)
    for neighbor in graph[vertex]:
        if predecessor[neighbor] == 0:
            predecessor[neighbor] = vertex
            dfs(graph, neighbor, predecessor, order)


def bfs(graph, start, predecessor, order):
    queue = deque([start])
    while queue:
        vertex = queue.popleft()
        order.append(vertex)
        for neighbor in graph[vertex]:
            if predecessor[neighbor] == 0:
                predecessor[neighbor] = vertex
                queue.append(neighbor)


def traverse_all(graph, visit):
    predecessor = [0] * len(graph)
    order = []
    for start in range(1, len(graph)):
        if predecessor[start] == 0:
            predecessor[start] = start
            visit(graph, start, predecessor, order)
    return order


def find_chain(graph, start, end, visit):
    predecessor = [0] * len(graph)
    predecessor[start] = start
    visit(graph, start, predecessor, [])
    if predecessor[end] == 0:
        return []

    chain = [end]
    while chain[-1] != start:
        chain.append(predecessor[chain[-1]])
    return chain[::-1]


def floyd_warshall(matrix):
    size = len(matrix)
    distance = [[value or UNREACHABLE for value in row] for row in matrix]
    next_vertex = [
        [j if value else None for j, value in enumerate(row)]
        for row in matrix
    ]

    for k in range(size):
        for i in range(size):
            for j in range(size):
                via_k = distance[i][k] + distance[k][j]
                if via_k < distance[i][j]:
                    distance[i][j] = via_k
                    next_vertex[i][j] = next_vertex[i][k]

    return distance, next_vertex


def shortest_path(distance, next_vertex, start, end):
    current, destination = start - 1, end - 1
    length = distance[current][destination]
    if length == UNREACHABLE:
        return []

    path = [start]
    for _ in range(length):
        current = next_vertex[current][destination]
        path.append(current + 1)
    return path


def print_chain(chain):
    if not chain:
        print("Цепи нет")
        return

    print("Длина:", len(chain) - 1)
    print("Путь:", " -> ".join(map(str, chain)))


def run_task(task, data, pair=None):
    print(f"Задача {task}. {TITLES[task]}")
    if task in (1, 3):
        sys.setrecursionlimit(max(sys.getrecursionlimit(), len(data) + 50))

    if task == 1:
        print("Порядок DFS:", *traverse_all(data, dfs))
    elif task == 2:
        print("Порядок BFS:", *traverse_all(data, bfs))
        print(f"Кратчайшая цепь из {pair[0]} в {pair[1]}:")
        print_chain(find_chain(data, *pair, bfs))
    elif task == 3:
        print(f"Проверяем цепь из {pair[0]} в {pair[1]}.")
        chain = find_chain(data, *pair, dfs)
        if chain:
            print("Цепь есть")
        print_chain(chain)
    else:
        distance, next_vertex = floyd_warshall(data)
        print("Матрица кратчайших расстояний C:")
        for row in distance:
            print(" ".join(f"{value:>3}" for value in row))
        print(f"Кратчайший путь из {pair[0]} в {pair[1]}:")
        print_chain(shortest_path(distance, next_vertex, *pair))


TITLES = {
    1: "Обход в глубину (DFS)",
    2: "Обход в ширину (BFS)",
    3: "Проверка и восстановление цепи (DFS)",
    4: "Алгоритм Флойда — Уоршелла",
}


def read_input(task):
    n = int(input())
    if n < 1 or (task == 4 and n >= UNREACHABLE):
        raise ValueError("Некорректное число вершин. Для задачи 4 нужно 1 ≤ n < 999.")

    rows = [list(map(int, input().split())) for _ in range(n)]
    if task == 4:
        if any(len(row) != n or any(value not in (0, 1) for value in row) for row in rows):
            raise ValueError("Матрица должна содержать n строк по n чисел 0 или 1.")
        data = rows
    else:
        if any(not 1 <= neighbor <= n for row in rows for neighbor in row):
            raise ValueError("Номера соседей должны быть от 1 до n.")
        data = [[]] + rows

    pair = None
    if task != 1:
        pair = tuple(map(int, input().split()))
        if len(pair) != 2 or any(not 1 <= vertex <= n for vertex in pair):
            raise ValueError("Укажи два номера вершин от 1 до n в одной строке.")

    return data, pair


def main():
    parser = argparse.ArgumentParser(description="Тема 7.3. Обходы графа и кратчайшие пути.")
    parser.add_argument("task", nargs="?", type=int, choices=TITLES, help="номер задачи")
    parser.add_argument("--input", action="store_true", help="прочитать граф из stdin")
    args = parser.parse_args()

    if args.input:
        if args.task is None:
            parser.error("для --input укажи номер задачи")
        try:
            data, pair = read_input(args.task)
        except EOFError:
            parser.error("не хватает строк входных данных")
        except ValueError as error:
            parser.error(str(error))
        run_task(args.task, data, pair)
        return

    tasks = (args.task,) if args.task else tuple(TITLES)
    for index, task in enumerate(tasks):
        if index:
            print()
        data = MATRIX if task == 4 else GRAPH
        pair = (1, 5) if task == 4 else (1, 6) if task in (2, 3) else None
        run_task(task, data, pair)


if __name__ == "__main__":
    main()
```
