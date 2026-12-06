"""Лабораторная работа: записи, множества и строки."""

import argparse
import json
from dataclasses import dataclass
from pathlib import Path
from random import Random
from statistics import median
from sys import getsizeof
from time import perf_counter_ns


SEED = 281126
REPEATS = 7
TARGET = "А"


@dataclass(frozen=True)
class Book:
    inv: int
    author: str
    year: int
    price: float


def insertion_sort(records, key):
    ordered = list(records)
    comparisons = 0
    for index in range(1, len(ordered)):
        current = ordered[index]
        current_key = key(current)
        position = index
        while position > 0:
            comparisons += 1
            if key(ordered[position - 1]) <= current_key:
                break
            ordered[position] = ordered[position - 1]
            position -= 1
        ordered[position] = current
    return ordered, comparisons


def characteristic(elements, size):
    flags = bytearray(size)
    for element in elements:
        flags[element - 1] = 1
    return flags


def days_mask(elements):
    mask = 0
    for element in elements:
        mask |= 1 << (element - 1)
    return mask


def days_from_flags(flags):
    return [day for day, present in enumerate(flags, start=1) if present]


def atm_operations():
    first_days = [1, 4, 8, 11, 16, 22, 30]
    second_days = [2, 4, 12, 16, 20, 25, 30, 31]
    first = characteristic(first_days, 31)
    second = characteristic(second_days, 31)
    pairs = list(zip(first, second, strict=True))
    union = bytearray(left | right for left, right in pairs)
    intersection = bytearray(left & right for left, right in pairs)
    difference = bytearray(left & (1 - right) for left, right in pairs)
    assert days_from_flags(union) == sorted(set(first_days) | set(second_days))
    assert days_from_flags(intersection) == sorted(set(first_days) & set(second_days))
    assert days_from_flags(difference) == sorted(set(first_days) - set(second_days))
    return {
        "first": first_days,
        "second": second_days,
        "first_flags": "".join("T" if bit else "F" for bit in first),
        "second_flags": "".join("T" if bit else "F" for bit in second),
        "union": days_from_flags(union),
        "intersection": days_from_flags(intersection),
        "difference": days_from_flags(difference),
        "memory_bytes": {
            "linear": getsizeof(first_days),
            "flags": getsizeof(first),
            "bits": getsizeof(days_mask(first_days)),
            "set": getsizeof(set(first_days)),
        },
    }


class LinkedString:
    """Строка в одном массиве. Звено состоит из ссылки и символа."""

    def __init__(self, text=""):
        self.cells = [0, 0, 3]
        self.tail = 0
        for symbol in text:
            self.insert_after(self.tail, symbol)

    def insert_after(self, anchor, text):
        """Вставить после известного звена. Нулевой якорь означает начало."""
        if not text:
            return
        link = anchor or 1
        successor = self.cells[link]
        first_new = self.cells[2]
        for offset, symbol in enumerate(text):
            address = first_new + 2 * offset
            next_link = address + 2 if offset + 1 < len(text) else successor
            self.cells.extend((next_link, symbol))
        self.cells[link] = first_new
        self.cells[2] = len(self.cells)
        if successor == 0:
            self.tail = self.cells[2] - 2

    def symbols(self):
        address = self.cells[1]
        while address:
            yield self.cells[address + 1]
            address = self.cells[address]

    def __str__(self):
        return "".join(self.symbols())

    def count(self, symbol):
        matches = 0
        address = self.cells[1]
        while address:
            matches += self.cells[address + 1] == symbol
            address = self.cells[address]
        return matches

    def delete_all(self, symbol):
        previous = 0
        address = self.cells[1]
        removed = 0
        while address:
            following = self.cells[address]
            if self.cells[address + 1] == symbol:
                self.cells[previous or 1] = following
                removed += 1
            else:
                previous = address
            address = following
        self.tail = previous
        return removed

    def delete_first(self, symbol):
        previous = 0
        address = self.cells[1]
        while address:
            following = self.cells[address]
            if self.cells[address + 1] == symbol:
                self.cells[previous or 1] = following
                if self.tail == address:
                    self.tail = previous
                return True
            previous, address = address, following
        return False


def count_sequential(symbols, target):
    matches = 0
    for symbol in symbols:
        matches += symbol == target
    return matches


def compact(symbols, target):
    position = 0
    for symbol in symbols:
        if symbol != target:
            symbols[position] = symbol
            position += 1
    removed = len(symbols) - position
    del symbols[position:]
    return removed


def milliseconds(action, prepare=lambda: (), *, calls=1):
    samples = []
    for _ in range(REPEATS):
        arguments = prepare()
        started = perf_counter_ns()
        for _ in range(calls):
            action(*arguments)
        samples.append((perf_counter_ns() - started) / calls / 1_000_000)
    return median(samples)


def sort_experiment(rng):
    rows = []
    for size in (384, 768, 1536):
        author_ranks = rng.sample(range(size), size)
        books = [
            Book(41000 + 3 * index, f"Автор {rank:04d}", rng.randint(1950, 2025), rng.randint(200, 2500))
            for index, rank in enumerate(author_ranks)
        ]
        shuffled = rng.sample(range(size), size)
        neighbors = rng.sample(range(0, size - 1, 2), 5)
        for field in ("inv", "author"):
            def key(book):
                return getattr(book, field)

            ordered = sorted(books, key=key)
            almost = ordered.copy()
            for index in neighbors:
                almost[index], almost[index + 1] = almost[index + 1], almost[index]
            cases = {
                "random": [ordered[index] for index in shuffled],
                "sorted": ordered,
                "reversed": ordered[::-1],
                "almost": almost,
            }
            for case, records in cases.items():
                sorted_records, comparisons = insertion_sort(records, key)
                assert sorted_records == ordered
                rows.append({
                    "size": size, "key": field, "case": case, "comparisons": comparisons,
                    "ms": milliseconds(lambda: insertion_sort(records, key), calls=15 if case in ("sorted", "almost") else 1),
                })
    return rows


def membership_experiment(rng):
    rows = []
    for size in (31, 100, 1000):
        values = rng.sample(range(1, size + 1), size // 2)
        queries = rng.choices(range(1, size + 1), k=100_000)
        flags = characteristic(values, size)
        mask = days_mask(values)
        hashed = set(values)
        checks = {
            "linear": lambda: sum(query in values for query in queries),
            "flags": lambda: sum(flags[query - 1] for query in queries),
            "bits": lambda: sum((mask >> (query - 1)) & 1 for query in queries),
            "set": lambda: sum(query in hashed for query in queries),
        }
        total = checks["set"]()
        assert all(check() == total for check in checks.values())
        rows.append({"size": size, **{name: milliseconds(check) for name, check in checks.items()}})
    return rows


def walk_experiment(rng):
    rows = []
    for size in (800, 3600, 14400):
        text = rng.choices("АТОМОВЕД", k=size)
        linked = LinkedString(text)
        assert linked.count(TARGET) == text.count(TARGET)
        rows.append({
            "size": size,
            "sequential_us": 1000 * milliseconds(lambda: count_sequential(text, TARGET), calls=20),
            "linked_us": 1000 * milliseconds(lambda: linked.count(TARGET), calls=20),
        })
    return rows


def list_mixed(symbols, insertions):
    for _ in range(2):
        for _ in range(insertions):
            symbols.insert(1, TARGET)
        count_sequential(symbols, TARGET)


def linked_mixed(linked, insertions):
    first = linked.cells[1]
    for _ in range(2):
        for _ in range(insertions):
            linked.insert_after(first, TARGET)
        linked.count(TARGET)


def mixed_experiment(rng):
    text = rng.choices("АТОМОВЕД", k=24_000)
    rows = []
    for insertions in (1, 5, 25, 100, 400, 1600):
        sequential = text.copy()
        linked = LinkedString(text)
        list_mixed(sequential, insertions)
        linked_mixed(linked, insertions)
        assert "".join(sequential) == str(linked)
        rows.append({
            "insertions": insertions,
            "sequential_ms": milliseconds(lambda values: list_mixed(values, insertions), lambda: (text.copy(),)),
            "linked_ms": milliseconds(lambda values: linked_mixed(values, insertions), lambda: (LinkedString(text),)),
        })
    return rows


def list_delete_100(symbols):
    for _ in range(100):
        del symbols[symbols.index(TARGET)]


def linked_delete_100(linked):
    for _ in range(100):
        linked.delete_first(TARGET)


def deletion_experiment(rng):
    single_rows = []
    mass_rows = []
    for size in (1000, 5000, 20000):
        other = rng.choices("ТОМОВЕД", k=size - size // 5)
        clustered = [TARGET] * (size // 5) + other
        scattered = clustered.copy()
        rng.shuffle(scattered)
        mass_rows.append({
            "size": size,
            "sequential_ms": milliseconds(lambda values: compact(values, TARGET), lambda: (scattered.copy(),)),
            "linked_ms": milliseconds(lambda values: values.delete_all(TARGET), lambda: (LinkedString(scattered),)),
        })
        for case, text in (("scattered", scattered), ("clustered", clustered)):
            sequential = text.copy()
            linked = LinkedString(text)
            list_delete_100(sequential)
            linked_delete_100(linked)
            assert "".join(sequential) == str(linked)
            single_rows.append({
                "size": size, "case": case,
                "sequential_ms": milliseconds(list_delete_100, lambda: (text.copy(),)),
                "linked_ms": milliseconds(linked_delete_100, lambda: (LinkedString(text),)),
            })
    return {"single": single_rows, "mass": mass_rows}


def check_edge_cases():
    for original, expected in (("АААА", ""), ("АТОМ", "ТОМ"), ("ТААМА", "ТМ"), ("ТОМ", "ТОМ"), ("", "")):
        linked = LinkedString(original)
        sequential = list(original)
        count = original.count(TARGET)
        assert linked.delete_all(TARGET) == compact(sequential, TARGET) == count
        assert str(linked) == "".join(sequential) == expected
        linked.insert_after(linked.tail, "К")
        assert str(linked) == expected + "К"

    linked = LinkedString()
    linked.insert_after(0, "ЭХО")
    assert str(linked) == "ЭХО"
    linked.insert_after(linked.cells[1], "ФА")
    assert str(linked) == "ЭФАХО"
    linked.insert_after(linked.tail, "М")
    assert str(linked) == "ЭФАХОМ"
    linked.insert_after(linked.tail, "")
    assert str(linked) == "ЭФАХОМ"
    assert not linked.delete_first("Я")
    assert linked.delete_first("М")
    linked.insert_after(linked.tail, "Т")
    assert str(linked) == "ЭФАХОТ"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", type=Path, help="Сохранить измерения в JSON.")
    arguments = parser.parse_args()
    check_edge_cases()
    rng = Random(SEED)
    control = "СЛОВО"
    results = {
        "sorting": sort_experiment(rng),
        "atm": atm_operations(),
        "membership": membership_experiment(rng),
        "representations": {
            text: {"sequential": [len(text), *text.encode("cp1251")], "linked": LinkedString(text).cells}
            for text in ("АТОМ", control)
        },
        "walk": walk_experiment(rng),
        "mixed": mixed_experiment(rng),
        "deletion": deletion_experiment(rng),
    }
    output = json.dumps(results, ensure_ascii=False, indent=2)
    if arguments.json:
        arguments.json.write_text(output + "\n", encoding="utf-8")
    else:
        print(output)


if __name__ == "__main__":
    main()
