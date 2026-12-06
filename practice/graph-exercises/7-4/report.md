# Практическое применение графов

## 1. Максимальный поток в водопроводной сети

На каждом шаге прибавка равна минимуму остаточных пропускных способностей вдоль пути.

1. $S\to A\to C\to T$. Остатки $2,2,4$, прибавка **2**, накопленный поток **2**. Узкие места — $S\to A$ и $A\to C$.
2. $S\to B\to C\to T$. Остатки $3,2,2$, прибавка **2**, накопленный поток **4**. Узкие места — $B\to C$ и $C\to T$.
3. $S\to B\to T$. Остатки $1,1$, прибавка **1**, накопленный поток **5**. Узкие места — $S\to B$ и $B\to T$.

Разрез между $\{S\}$ и $\{A,B,C,T\}$ имеет пропускную способность $2+3=5$. Найденный поток достигает этой верхней границы. **Максимальный поток равен 5.** На первом шаге в таблице PDF указана дуга $C\to T$, хотя её исходная пропускная способность равна 4.

## 2. Критические пути в первой сети PERT

Ранний срок события равен максимуму из ранних сроков предыдущих событий плюс длительности входящих работ. Поздние сроки считаем в обратном порядке, начиная со срока завершения проекта.

$$
\begin{array}{c|rrrrr}
\text{Вершина} & 1&2&3&4&5\\
\hline
\text{Ранний срок} & 0&4&6&10&13\\
\text{Поздний срок} & 0&4&6&10&13
\end{array}
$$

При обратном проходе от вершины 5 идём через 4 к 3. В вершину 3 можно прийти двумя способами с одинаковой длительностью. Прямая работа $1\to3$ занимает 6 дней, а работы $1\to2\to3$ занимают $4+2=6$ дней. Поэтому **критических пути два**:

- $1\to3\to4\to5$ — $6+4+3=13$ дней.
- $1\to2\to3\to4\to5$ — $4+2+4+3=13$ дней.

Полные резервы работ $1\to2$ и $2\to3$ равны нулю. Резервы работ $2\to4$ и $3\to5$ составляют по 3 дня. В PDF приведён только первый критический путь и завышены резервы работ второго пути. **Длительность комплекса — 13 дней.**

## 3. Максимальный поток методом Форда — Фулкерсона

Ищем путь в остаточной сети. После каждой прибавки уменьшаем остаток на дугах пути и увеличиваем на столько же остаток на обратных дугах. Обратная дуга позволяет отменить часть ранее направленного потока, если потребуется изменить маршрут.

1. **$S\to A\to C\to T$.** Остатки $4,2,2$. Узкие места — $A\to C$ и $C\to T$. Прибавка **2**, накопленный поток **2**. Насыщаются $A\to C$ и $C\to T$.
2. **$S\to B\to D\to T$.** Остатки $3,4,5$. Узкое место — $S\to B$. Прибавка **3**, накопленный поток **5**. Насыщается $S\to B$.
3. **$S\to A\to B\to D\to T$.** Остатки $2,3,1,2$. Узкое место — $B\to D$. Прибавка **1**, накопленный поток **6**. Насыщается $B\to D$.

**Проверка разрезом.** Возьмём $\{S,A,B\}$ со стороны источника и $\{C,D,T\}$ со стороны стока. Из первой части во вторую идут $A\to C$ и $B\to D$. Их суммарная пропускная способность $2+4=6$. Найденный поток равен пропускной способности этого разреза, поэтому **максимальный поток равен 6**.

## 4. Критические пути во второй сети PERT

Вычисляем ранние сроки в топологическом порядке $1,2,3,4,5$.

$$
\begin{array}{c|l|r}
\text{Вершина} & \text{Расчёт} & \text{Ранний срок}\\
\hline
1 & \text{старт} & 0\\
2 & 0+7 & 7\\
3 & 0+6 & 6\\
4 & \max(7+4,\ 6+5) & 11\\
5 & \max(6+8,\ 11+4) & 15
\end{array}
$$

**Обратный проход.** Обозначим поздний срок вершины $i$ через $L_i$. Начинаем с $L_5=15$ и для каждой вершины выбираем минимальный срок по исходящим работам:

- $L_4=15-4=11$.
- $L_3=\min(11-5,\ 15-8)=6$.
- $L_2=11-4=7$.
- $L_1=\min(7-7,\ 6-6)=0$.

При восстановлении пути из вершины 5 идём назад через вершину 4. В вершину 4 входят две работы без резерва: $2\to4$ и $3\to4$. Поэтому обратный проход ветвится и даёт оба критических пути:

- **$1\to2\to4\to5$** — $7+4+4=15$ дней.
- **$1\to3\to4\to5$** — $6+5+4=15$ дней.

Полный резерв работы $i\to j$ длительностью $d_{ij}$ вычисляется по формуле $L_j-E_i-d_{ij}$, где $E_i$ — ранний срок начала.

$$
\begin{array}{c|l|r}
\text{Работа} & \text{Расчёт} & \text{Резерв, дни}\\
\hline
1\to2 & 7-0-7 & 0\\
1\to3 & 6-0-6 & 0\\
2\to4 & 11-7-4 & 0\\
3\to4 & 11-6-5 & 0\\
3\to5 & 15-6-8 & 1\\
4\to5 & 15-11-4 & 0
\end{array}
$$

**Длительность комплекса — 15 дней.** Работу $3\to5$ можно сдвинуть на один день без изменения срока завершения комплекса.

## Python для задач 3 и 4

В задаче 3 программа ищет дополняющие пути обходом в ширину. В задаче 4 она строит топологический порядок, рассчитывает ранние и поздние сроки и собирает все критические пути по работам с нулевым резервом.

```python
from collections import defaultdict, deque


def maximum_flow(edges, source, sink):
    residual = defaultdict(dict)
    for start, end, capacity in edges:
        residual[start][end] = residual[start].get(end, 0) + capacity
        residual[end].setdefault(start, 0)

    total = 0
    steps = []
    while True:
        parent = {source: None}
        queue = deque([source])
        while queue and sink not in parent:
            vertex = queue.popleft()
            for neighbor, capacity in residual[vertex].items():
                if capacity > 0 and neighbor not in parent:
                    parent[neighbor] = vertex
                    queue.append(neighbor)

        if sink not in parent:
            return total, steps

        path = [sink]
        while path[-1] != source:
            path.append(parent[path[-1]])
        path.reverse()

        arcs = list(zip(path, path[1:]))
        bottleneck = min(residual[start][end] for start, end in arcs)
        for start, end in arcs:
            residual[start][end] -= bottleneck
            residual[end][start] += bottleneck

        total += bottleneck
        steps.append((path, bottleneck, total))


def pert(activities):
    outgoing = defaultdict(list)
    degree = {}
    for start, end, days in activities:
        outgoing[start].append((end, days))
        degree.setdefault(start, 0)
        degree[end] = degree.get(end, 0) + 1

    roots = [vertex for vertex in degree if degree[vertex] == 0]
    queue = deque(roots)
    order = []
    early = dict.fromkeys(degree, 0)
    while queue:
        start = queue.popleft()
        order.append(start)
        for end, days in outgoing[start]:
            early[end] = max(early[end], early[start] + days)
            degree[end] -= 1
            if degree[end] == 0:
                queue.append(end)

    if len(order) != len(degree):
        raise ValueError("В сети PERT обнаружен цикл.")

    duration = max(early.values())
    late = dict.fromkeys(order, duration)
    for start in reversed(order):
        for end, days in outgoing[start]:
            late[start] = min(late[start], late[end] - days)

    reserves = {
        (start, end): late[end] - early[start] - days
        for start, end, days in activities
    }
    paths_to = defaultdict(list, {root: [(root,)] for root in roots})
    for start in order:
        for end, _ in outgoing[start]:
            if reserves[start, end] == 0:
                paths_to[end].extend(path + (end,) for path in paths_to[start])

    critical_paths = [
        path
        for vertex in order
        if not outgoing[vertex] and early[vertex] == duration
        for path in paths_to[vertex]
    ]
    return duration, critical_paths, reserves


if __name__ == "__main__":
    pipes = [
        ("S", "A", 4), ("S", "B", 3),
        ("A", "C", 2), ("A", "B", 3),
        ("B", "D", 4), ("C", "D", 3),
        ("C", "T", 2), ("D", "T", 5),
    ]
    activities = [
        (1, 2, 7), (1, 3, 6), (2, 4, 4),
        (3, 4, 5), (3, 5, 8), (4, 5, 4),
    ]

    print("Задача 3. Максимальный поток")
    flow, steps = maximum_flow(pipes, "S", "T")
    for number, (path, bottleneck, accumulated) in enumerate(steps, 1):
        route = " -> ".join(path)
        print(f"Шаг {number}: {route} | узкое место: {bottleneck} | поток: {accumulated}")
    print("Максимальный поток:", flow)

    print("\nЗадача 4. Критический путь")
    duration, paths, reserves = pert(activities)
    print("Длительность комплекса (дней):", duration)
    print("Критические пути:")
    for path in paths:
        print(" -> ".join(map(str, path)))
    print("Резервы работ (дней):")
    for (start, end), reserve in reserves.items():
        print(f"{start} -> {end}: {reserve}")
```

## Результат запуска

![Вывод программы для задач 3 и 4](figure-01.png)

Вывод программы совпадает с ручным решением. В задаче 3 получены те же три пути с прибавками 2, 3 и 1. В задаче 4 совпали оба критических пути, общая длительность и резервы всех работ.
