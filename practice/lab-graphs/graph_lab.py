import argparse
import random
from collections import deque
from math import inf
from statistics import median
from time import perf_counter

ALPHABET = "АБВГДЕЁЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯ"
NAME = "ПИВКИН ЕГОР"
TEXT = NAME + ". СЕМЬ РАЗ ОТМЕРЬ, ОДИН РАЗ ОТРЕЖЬ. БЕЗ ТРУДА НЕ ВЫТАЩИШЬ И РЫБКУ ИЗ ПРУДА"
CLASSMATES = ["АБЛЯШЕВ ДОМИНИК", "БЕЛОСЛУДЦЕВА ВАЛЕРИЯ", "ЛИТВИНЕНКО АРТ", "СЕДОВ ДАНИИЛ"]


def letters(text):
    return [c for c in text.upper() if c in ALPHABET]


def graph(text):
    word = letters(text)
    vertices = [c for c in ALPHABET if c in word]
    neighbors = {c: [] for c in vertices}
    edges = []
    # Соединяем соседние буквы без петель и дублей.
    for a, b in zip(word, word[1:]):
        if a != b and b not in neighbors[a]:
            neighbors[a].append(b)
            neighbors[b].append(a)
            edges.append((a, b))
    for row in neighbors.values():
        row.sort(key=ALPHABET.index)
    return vertices, neighbors, edges


def dfs(neighbors, start=None):
    vertices = list(neighbors)
    index = {letter: i for i, letter in enumerate(vertices)}
    marked = [False] * len(vertices)
    order = []
    parent = {}
    checks = 0

    # DFS рекурсивно обходит непосещённых соседей.
    def visit(a):
        nonlocal checks
        marked[index[a]] = True
        order.append(a)
        for b in neighbors[a]:
            checks += 1
            if not marked[index[b]]:
                parent[b] = a
                visit(b)

    roots = vertices if start is None else [start]
    for a in roots:
        if not marked[index[a]]:
            parent[a] = None
            visit(a)
    return order, parent, checks


def bfs(neighbors, start):
    # Запись в parent отмечает вершину при добавлении в очередь.
    queue = deque([start])
    parent = {start: None}
    order = []
    checks = 0
    while queue:
        a = queue.popleft()
        order.append(a)
        for b in neighbors[a]:
            checks += 1
            if b not in parent:
                parent[b] = a
                queue.append(b)
    return order, parent, checks


def chain(parent, end):
    path = []
    while end is not None:
        path.append(end)
        end = parent[end]
    return path[::-1]


def weights(vertices, neighbors):
    matrix = []
    for a in vertices:
        row = []
        for b in vertices:
            if a == b:
                row.append(0)
            elif b in neighbors[a]:
                row.append(abs(ALPHABET.index(a) - ALPHABET.index(b)))
            else:
                row.append(inf)
        matrix.append(row)
    return matrix


def floyd(weight):
    n = len(weight)
    distance = [row[:] for row in weight]
    step = [[j if weight[i][j] != inf else None for j in range(n)] for i in range(n)]
    # На каждом шаге проверяем путь через вершину k.
    for k in range(n):
        for i in range(n):
            for j in range(n):
                candidate = distance[i][k] + distance[k][j]
                if candidate < distance[i][j]:
                    distance[i][j] = candidate
                    step[i][j] = step[i][k]  # Первый шаг нового пути.
    return distance, step


def weighted_path(vertices, step, a, b):
    i, j = vertices.index(a), vertices.index(b)
    if step[i][j] is None:
        return []
    path = [a]
    while i != j:
        i = step[i][j]
        path.append(vertices[i])
    return path


def prefix(n):
    word = []
    for c in letters(TEXT):
        word.append(c)
        if len(set(word)) == n:
            return "".join(word)
    raise ValueError("В тексте не хватает разных букв")


def measure(function, repeats):
    times = []
    for _ in range(7):
        start = perf_counter()
        for _ in range(repeats):
            function()
        times.append((perf_counter() - start) / repeats * 1_000_000)
    return median(times)


def experiments(classmates, plot):
    print("\nДиаметры: данные одногруппников")
    for text in classmates or CLASSMATES:
        vertices, neighbors, _ = graph(text)
        distance, _ = floyd(weights(vertices, neighbors))
        print(f"{text}: длина фамилии {len(letters(text.split()[0]))}; "
              f"n={len(vertices)}; диаметр {max(map(max, distance))}")

    print("\nМасштабирование Флойда (мкс за запуск):")
    sizes = [5, 10, 15, 20]
    times = []
    for n in sizes:
        text = prefix(n)
        vertices, neighbors, edges = graph(text)
        weight = weights(vertices, neighbors)
        elapsed = measure(lambda: floyd(weight), 200)
        times.append(elapsed)
        print(f"n={n:2}; n³={n**3:4}; t={elapsed:.3f}; m={len(edges)}; строка {text}")

    lists = [[vertices.index(b) for b in neighbors[a]] for a in vertices]
    matrix = [[int(j in row) for j in range(len(vertices))] for row in lists]
    rng = random.Random(42)
    pairs = [(rng.randrange(len(vertices)), rng.randrange(len(vertices))) for _ in range(1000)]

    def matrix_checks():
        return sum(matrix[i][j] for i, j in pairs)

    def list_checks():
        return sum(j in lists[i] for i, j in pairs)

    assert matrix_checks() == list_checks()
    print(f"\nПроверка смежности: {len(pairs)} пар, смежных {matrix_checks()}; seed=42")
    print(f"Матрица: {measure(matrix_checks, 500):.3f} мкс за 1000 проверок")
    print(f"Списки: {measure(list_checks, 500):.3f} мкс за 1000 проверок")

    if plot:
        import matplotlib.pyplot as plt

        plt.figure(figsize=(8, 4.5))
        plt.plot([n**3 for n in sizes], times, "o-")
        for n, elapsed in zip(sizes, times):
            plt.annotate(f"n = {n}", (n**3, elapsed), xytext=(5, 6), textcoords="offset points")
        plt.xlabel("n³")
        plt.ylabel("Время, мкс")
        plt.title("Время работы алгоритма Флойда")
        plt.grid(alpha=0.25)
        plt.tight_layout()
        plt.savefig(plot, dpi=160)
        plt.close()


def print_matrix(title, vertices, columns, matrix):
    print(f"\n{title}")
    print("    " + " ".join(f"{c:>3}" for c in columns))
    for a, row in zip(vertices, matrix):
        print(f"{a:>3} " + " ".join(f"{value:>3}" for value in row))


def main():
    parser = argparse.ArgumentParser(description="Лабораторная работа по графам")
    parser.add_argument("--path", nargs=2, default=["П", "Н"])
    parser.add_argument("--experiments", action="store_true")
    parser.add_argument("--plot")
    parser.add_argument("--classmates", nargs="+")
    args = parser.parse_args()

    vertices, neighbors, edges = graph(NAME)
    a, b = [c.upper() for c in args.path]
    if a not in vertices or b not in vertices:
        parser.error("обе буквы --path должны быть вершинами графа")
    if args.classmates and (len(args.classmates) not in (3, 4)
                            or any(not letters(text) for text in args.classmates)):
        parser.error("укажи 3–4 исходные строки с русскими буквами")

    n, m = len(vertices), len(edges)
    print(f"Граф: {NAME}; n={n}; m={m}")
    print("Вершины:", ", ".join(vertices))
    print("Рёбра:", ", ".join(f"{u}–{v}" for u, v in edges))
    adjacency = [[int(v in neighbors[u]) for v in vertices] for u in vertices]
    incidence = [[int(u in edge) for edge in edges] for u in vertices]
    print_matrix("Матрица смежности", vertices, vertices, adjacency)
    print_matrix("Матрица инцидентности", vertices, [f"{u}–{v}" for u, v in edges], incidence)
    print("\nСписки:", neighbors)
    print(f"Сумма степеней: {sum(len(row) for row in neighbors.values())}; ячейки: {n*n}, {n*m}, {n+2*m}")

    order, _, checks = dfs(neighbors)
    print(f"\nПолный DFS: {' → '.join(order)}; просмотрено {checks}")
    surname = NAME.split()[0]
    start, end = surname[0], surname[-1]
    for algorithm in (dfs, bfs):
        order, parent, checks = algorithm(neighbors, start)
        path = chain(parent, end)
        print(f"{algorithm.__name__.upper()} от {start}: {' → '.join(order)}; просмотрено {checks}; "
              f"цепь {' → '.join(path)}; длина в рёбрах: {len(path) - 1}")

    weight = weights(vertices, neighbors)
    distance, step = floyd(weight)
    print_matrix("Весовая матрица", vertices, vertices, weight)
    print_matrix("Матрица кратчайших расстояний", vertices, vertices, distance)
    path = weighted_path(vertices, step, a, b)
    print(f"Путь {a}–{b}: {' → '.join(path)}; вес {distance[vertices.index(a)][vertices.index(b)]}")
    diameter = max(map(max, distance))
    farthest = [f"{u}–{v}" for i, u in enumerate(vertices)
                for j, v in enumerate(vertices) if i < j and distance[i][j] == diameter]
    print(f"Диаметр: {diameter} ({', '.join(farthest)})")
    odd = [u for u in vertices if len(neighbors[u]) % 2]
    active = {u for u in vertices if neighbors[u]}
    connected = not active or active <= set(bfs(neighbors, next(iter(active)))[0])
    print(f"Эйлеров путь: {'да' if connected and len(odd) in (0, 2) else 'нет'}; "
          f"нечётные вершины: {', '.join(odd)}")

    if args.experiments or args.plot or args.classmates:
        experiments(args.classmates, args.plot)


if __name__ == "__main__":
    main()
