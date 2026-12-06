"""ПР Big-O, часть 2, задание 4 (вариант B).
Сравнение пузырьковой сортировки O(n^2) и быстрой сортировки O(n log n).
Выполнил: Пивкин Егор, группа 9/3-РПО-24/1
"""
import random
import sys
import time


def bubble_sort(a):
    a = a[:]                       # не портим исходный массив
    n = len(a)
    for i in range(n - 1):
        swapped = False
        for j in range(n - 1 - i):
            if a[j] > a[j + 1]:
                a[j], a[j + 1] = a[j + 1], a[j]
                swapped = True
        if not swapped:            # массив уже отсортирован — выходим раньше
            break
    return a


def quick_sort(a):
    a = a[:]

    def part(lo, hi):              # схема Хоара, опорный — средний элемент
        p = a[(lo + hi) // 2]
        i, j = lo, hi
        while i <= j:
            while a[i] < p:
                i += 1
            while a[j] > p:
                j -= 1
            if i <= j:
                a[i], a[j] = a[j], a[i]
                i += 1
                j -= 1
        return i, j

    stack = [(0, len(a) - 1)]      # итеративно, без ограничения глубины рекурсии
    while stack:
        lo, hi = stack.pop()
        if lo < hi:
            i, j = part(lo, hi)
            stack.append((lo, j))
            stack.append((i, hi))
    return a


def measure(f, data):
    t = time.perf_counter()
    res = f(data)
    return (time.perf_counter() - t) * 1000, res


if __name__ == '__main__':
    random.seed(42)
    sizes = [int(s) for s in sys.argv[1:]] or [1_000, 10_000, 100_000]
    print(f"{'Размер':>8} | {'Пузырьковая, мс':>16} | {'Быстрая, мс':>12} | Во сколько раз быстрее")
    for n in sizes:
        data = [random.randint(0, 1_000_000) for _ in range(n)]
        tb, rb = measure(bubble_sort, data)
        tq, rq = measure(quick_sort, data)
        assert rb == rq == sorted(data)
        print(f"{n:>8} | {tb:>16.1f} | {tq:>12.1f} | {tb / tq:>8.0f}", flush=True)
