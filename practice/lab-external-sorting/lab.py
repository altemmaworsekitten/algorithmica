"""Проверки и эксперименты для восьми задач по файлам и внешней сортировке."""

import argparse
import json
from bisect import bisect_right
from dataclasses import asdict
from itertools import chain, groupby, islice
from pathlib import Path
from random import Random
from statistics import mean
from tempfile import TemporaryDirectory

from external_sort import Transfers, merge_files, natural_merge, one_phase, replacement_selection, two_phase


SEED = 71226


def write_numbers(path, values):
    with path.open("w", encoding="ascii") as stream:
        stream.writelines(f"{value}\n" for value in values)


def read_numbers(path):
    with path.open(encoding="ascii") as stream:
        yield from map(int, stream)


def check_permutation(path, size):
    # The input is a permutation of range(size). Verify the result in one scan.
    count = 0
    for count, value in enumerate(read_numbers(path), start=1):
        assert value == count - 1, (count, value)
    assert count == size, (count, size)


def task_1(folder, rng):
    source = folder / "records.bin"
    count, width, base = 50_000, 200, 1_000_000
    with source.open("wb") as stream:
        for number in range(1, count + 1):
            record = str(number).encode("ascii").ljust(width, b" ")
            stream.write(record)
    assert source.stat().st_size == count * width
    number = 12_345
    offset = (number - 1) * width
    with source.open("rb") as stream:
        for wanted in (1, number, count):
            stream.seek((wanted - 1) * width)
            received = stream.read(width)
            assert len(received) == width and int(received) == wanted
    return {"record_number": number, "offset_bytes": offset, "absolute_address": base + offset,
            "file_bytes": source.stat().st_size, "read_record": number}


def build_sparse_index(source, block_size):
    """Store the first key and byte offset of each block."""
    keys, offsets = [], []
    offset = 0
    with source.open("rb") as stream:
        for index, line in enumerate(stream):
            if index % block_size == 0:
                keys.append(int(line))
                offsets.append(offset)
            offset += len(line)
    return keys, offsets


def isam_lookup(stream, index, block_size, key):
    keys, offsets = index
    block = bisect_right(keys, key) - 1
    if block < 0:
        return None
    stream.seek(offsets[block])
    for value in map(int, islice(stream, block_size)):
        if value == key:
            return value
        if value > key:
            break
    return None


def task_2(folder, rng):
    source = folder / "indexed.txt"
    size, block_size = 100_000, 100
    write_numbers(source, range(0, 2 * size, 2))
    index = build_sparse_index(source, block_size)
    assert len(index[0]) == len(index[1]) == 1_000
    queries = rng.sample(range(-1, 2 * size + 1), 1_000)
    requested = set(queries)
    # The independent reference reads every record without using the index.
    present = {value for value in read_numbers(source) if value in requested}
    with source.open("rb") as stream:
        replies = [isam_lookup(stream, index, block_size, key) for key in queries]
        for boundary in (-1, 0, 198, 200, 199_998, 199_999, 200_000):
            expected = boundary if 0 <= boundary < 2 * size and boundary % 2 == 0 else None
            assert isam_lookup(stream, index, block_size, boundary) == expected
    assert replies == [key if key in present else None for key in queries]
    return {"records": size, "block_size": block_size, "index_entries": len(index[0]),
            "queries": len(queries), "hits": len(present), "misses": len(queries) - len(present)}


def merge_sorted_files(source_a, source_b, destination):
    comparisons = 0
    with (
        source_a.open(encoding="ascii") as left_stream,
        source_b.open(encoding="ascii") as right_stream,
        destination.open("w", encoding="ascii") as output,
    ):
        left, right = map(int, left_stream), map(int, right_stream)
        a, b = next(left, None), next(right, None)
        while a is not None and b is not None:
            comparisons += 1
            if a <= b:
                output.write(f"{a}\n")
                a = next(left, None)
            else:
                output.write(f"{b}\n")
                b = next(right, None)
        tail = chain((a,), left) if a is not None else chain((b,), right)
        output.writelines(f"{value}\n" for value in tail if value is not None)
    return comparisons


def task_3(folder, rng):
    left, right, result = (folder / name for name in ("left.txt", "right.txt", "merged.txt"))

    def compare(first, second):
        write_numbers(left, first)
        write_numbers(right, second)
        comparisons = merge_sorted_files(left, right, result)
        assert list(read_numbers(result)) == sorted(first + second)
        return comparisons

    maximum = 1_999
    interleaved = compare(list(range(0, 2_000, 2)), list(range(1, 2_000, 2)))
    assert interleaved == maximum
    trials = []
    for _ in range(100):
        first = sorted(rng.randrange(10_000) for _ in range(1_000))
        second = sorted(rng.randrange(10_000) for _ in range(1_000))
        trials.append(compare(first, second))
    assert max(trials) <= maximum
    return {"pairs": len(trials), "minimum_comparisons": min(trials),
            "average_comparisons": mean(trials), "maximum_comparisons": max(trials),
            "interleaved_comparisons": interleaved}


def task_4(folder, rng):
    source, result = folder / "trace.txt", folder / "sorted.txt"
    numbers = [33, 11, 44, 55, 22, 31, 43, 56]
    write_numbers(source, numbers)
    trace = []

    def series(path, width):
        values = list(read_numbers(path))
        return [values[start : start + width] for start in range(0, len(values), width)]

    def observe(width, left, right, merged):
        trace.append({"input_run_length": width, "left": series(left, width),
                      "right": series(right, width), "merged": series(merged, 2 * width)})

    rounds = two_phase(source, result, Transfers(), verbose=observe)
    expected = [
        [[22, 33], [11, 31], [43, 44], [55, 56]],
        [[22, 33, 43, 44], [11, 31, 55, 56]],
        [sorted(numbers)],
    ]
    assert [step["merged"] for step in trace] == expected
    assert list(read_numbers(result)) == sorted(numbers)
    return {"rounds": rounds, "trace": trace}


def prepare_input(path, size, rng, order):
    values = list(range(size))
    if order == "random":
        rng.shuffle(values)
    elif order == "almost":
        # Exchange 10% of disjoint neighbouring pairs, so 10% of records move.
        for start in rng.sample(range(0, size - 1, 2), size // 20):
            values[start], values[start + 1] = values[start + 1], values[start]
    write_numbers(path, values)


def task_5(folder, rng):
    source, result = folder / "input.txt", folder / "sorted.txt"
    size = 100_000
    prepare_input(source, size, rng, "random")
    modes = {}
    for algorithm in (two_phase, one_phase):
        transfers = Transfers()
        rounds = algorithm(source, result, transfers)
        check_permutation(result, size)
        modes[algorithm.__name__] = {"rounds": rounds, **asdict(transfers),
                                     "total_opens": transfers.read_opens + transfers.write_opens}
    return {"records": size, **modes}


def task_6(folder, rng):
    source, result = folder / "natural-input.txt", folder / "sorted.txt"
    size = 1_000_000
    modes = {}
    for order in ("random", "sorted", "almost"):
        prepare_input(source, size, rng, order)
        transfers = Transfers()
        runs = natural_merge(source, result, transfers)
        check_permutation(result, size)
        modes[order] = {"initial_runs": runs[0], "initial_mean_length": size / runs[0],
                        "merge_rounds": len(runs) - 1, "split_scans": len(runs), "run_counts": runs}
    return {"records": size, **modes}


def task_7(folder, rng):
    source = folder / "replacement-input.txt"
    size, memory = 100_000, 1_000
    modes = {}
    for order in ("random", "almost"):
        averages = []
        run_counts = []
        for _ in range(10):
            prepare_input(source, size, rng, order)
            groups = groupby(replacement_selection(read_numbers(source), memory), key=lambda item: item[0])
            lengths = []
            for _, series in groups:
                length = 0
                previous = None
                for _, value in series:
                    assert previous is None or value >= previous
                    previous = value
                    length += 1
                lengths.append(length)
            assert sum(lengths) == size
            averages.append(mean(lengths))
            run_counts.append(len(lengths))
        modes[order] = {"trials": len(averages), "mean_run_length": mean(averages), "run_counts": run_counts}
    return {"records": size, "memory": memory, **modes}


def task_8(folder, rng):
    source, result = folder / "experiment.txt", folder / "sorted.txt"
    size, memory, block = 100_000, 1_000, 10
    fan_in = memory // block
    prepare_input(source, size, rng, "random")
    modes = {}
    for mode, ways, replace in (("binary", 2, False), ("multiway", fan_in, False),
                                ("replacement_multiway", fan_in, True)):
        transfers = Transfers()
        runs, rounds = merge_files(source, result, memory, ways, transfers, replacement=replace)
        check_permutation(result, size)
        modes[mode] = {"fan_in": ways, "initial_runs": runs, "merge_rounds": rounds,
                       "read": transfers.records_read, "written": transfers.records_written,
                       "record_transfers": transfers.records_read + transfers.records_written}
    return {"records": size, "memory": memory, "block": block, **modes}


TASKS = (task_1, task_2, task_3, task_4, task_5, task_6, task_7, task_8)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--task", type=int, choices=range(1, 9), action="append",
                        help="Номер задачи. Можно передать несколько раз. По умолчанию выполняются все.")
    parser.add_argument("--json", type=Path, help="Записать результаты в файл вместо терминала.")
    args = parser.parse_args()
    numbers = args.task or range(1, 9)
    results = {}
    with TemporaryDirectory(prefix="external-sorting-") as temp:
        for number in dict.fromkeys(numbers):
            folder = Path(temp) / str(number)
            folder.mkdir()
            results[number] = TASKS[number - 1](folder, Random(SEED + number))
    data = json.dumps(results, ensure_ascii=False, indent=2) + "\n"
    if args.json:
        args.json.write_text(data, encoding="utf-8")
    else:
        print(data, end="")


if __name__ == "__main__":
    main()
