"""Task 1_2. Поиск в упорядоченном списке.
Задача 1 — последовательный поиск (алгоритм 3.3), базовая и улучшенная версии.
Задача 2 — бинарный поиск (алгоритм 3.4) с трассировкой.
Выполнил: Пивкин Егор, группа 9/3-РПО-24/1
"""


# ---------- Задача 1 ----------
def seq_search_basic(a, x):
    """Базовая версия: идём, пока i < n и a[i] < x.
    Возвращает (индекс или -1, число сравнений: и ключей, и проверок границы i < n)."""
    cmp = 0
    n = len(a)
    i = 0
    while True:
        cmp += 1                      # проверка границы i < n
        if not i < n:
            break
        cmp += 1                      # сравнение ключа a[i] < x
        if not a[i] < x:
            break
        i += 1
    cmp += 1                          # проверка i < n после цикла
    if i < n:
        cmp += 1                      # сравнение a[i] == x
        if a[i] == x:
            return i, cmp
    return -1, cmp


def seq_search_improved(a, x):
    """Улучшенная версия: сначала проверяем, что последний элемент не меньше x.
    Тогда в цикле не нужна проверка границы — её роль выполняет сам последний элемент."""
    cmp = 0
    n = len(a)
    if n == 0:
        return -1, cmp
    cmp += 1                          # предварительная проверка a[n-1] < x
    if a[n - 1] < x:
        return -1, cmp
    # Теперь гарантированно есть a[i] >= x, поэтому проверка i < n в цикле не нужна
    i = 0
    while True:
        cmp += 1                      # сравнение a[i] < x
        if a[i] >= x:
            break
        i += 1
    cmp += 1                          # сравнение a[i] == x
    return (i if a[i] == x else -1), cmp


# ---------- Задача 2 ----------
def binary_search(a, x):
    """Бинарный поиск по алгоритму 3.4. Возвращает (индекс или -1, число итераций, трасса)."""
    rows = []
    i, j = 0, len(a) - 1
    it = 0
    while i <= j:
        it += 1
        m = (i + j) // 2
        if a[m] == x:
            rows.append((it, i, j, m, a[m], '=', 'найден'))
            return m, it, rows
        if a[m] < x:
            rows.append((it, i, j, m, a[m], '<', f'i = {m + 1}'))
            i = m + 1
        else:
            rows.append((it, i, j, m, a[m], '>', f'j = {m - 1}'))
            j = m - 1
    rows.append(('-', i, j, '-', '-', '-', 'i > j → выход'))
    return -1, it, rows


def print_trace(rows):
    print(f"{'итер':>4} | {'i':>2} | {'j':>2} | {'m':>2} | {'a[m]':>4} | сравн. | действие")
    for r in rows:
        print(f"{str(r[0]):>4} | {r[1]:>2} | {r[2]:>2} | {str(r[3]):>2} | {str(r[4]):>4} | {r[5]:^6} | {r[6]}")


if __name__ == '__main__':
    a = [2, 5, 8, 12, 16, 23, 38, 56, 72, 91]
    print('Список:', a)

    print('\n=== Задача 1: последовательный поиск ===')
    cases = [
        ('элемент в начале', a, 2),
        ('элемент в середине', a, 16),
        ('элемент в последней ячейке', a, 91),
        ('x больше всех', a, 100),
        ('x меньше первого', a, 1),
        ('элемента нет (внутри диапазона)', a, 20),
        ('пустой список', [], 5),
    ]
    print(f"{'случай':<34} | x   | базовая (инд, сравн.) | улучш. (инд, сравн.)")
    for name, lst, x in cases:
        b = seq_search_basic(lst, x)
        im = seq_search_improved(lst, x)
        assert b[0] == im[0]
        print(f"{name:<34} | {x:<3} | {str(b):<21} | {im}")

    print('\nНеотсортированный список [10, 3, 7, 1], ищем 7:',
          seq_search_improved([10, 3, 7, 1], 7), '-> неверно, элемент есть на индексе 2')

    print('\n=== Задача 2: бинарный поиск ===')
    for x in (72, 40):
        idx, it, rows = binary_search(a, x)
        print(f'\nИщем {x}: результат {idx}, итераций {it}')
        print_trace(rows)

    print('\nГраничные случаи:')
    edge = [([7], 7), ([7], 3), (a, 2), (a, 91), ([4, 9], 4), ([4, 9], 9), ([4, 9], 6), ([], 1)]
    for lst, x in edge:
        idx, it, _ = binary_search(lst, x)
        expect = lst.index(x) if x in lst else -1
        assert idx == expect, (lst, x)
        print(f'  {str(lst):<40} x={x:<3} -> {idx:>2} (итераций: {it})')

    big = list(range(1000))
    worst_bin = max(binary_search(big, x)[1] for x in range(-1, 1001))
    worst_seq = max(seq_search_improved(big, x)[1] for x in range(-1, 1001))
    print(f'\nn = 1000: худший случай бинарного = {worst_bin} итераций, '
          f'последовательного (улучш.) = {worst_seq} сравнений')
    print('Все проверки пройдены.')
