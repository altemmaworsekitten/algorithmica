"""Внешняя сортировка текстового файла, по одному целому числу в записи."""

from contextlib import ExitStack
from dataclasses import dataclass
from heapq import heapify, heappop, heappush, merge
from itertools import groupby, islice
from pathlib import Path
from tempfile import TemporaryDirectory


@dataclass
class Transfers:
    read_opens: int = 0
    write_opens: int = 0
    records_read: int = 0
    records_written: int = 0

    def open(self, path, mode):
        stream = path.open(mode, encoding="ascii")
        if mode == "r":
            self.read_opens += 1
        else:
            self.write_opens += 1
        return stream

    def values(self, stream, *, stop_at_separator=False):
        for line in stream:
            if stop_at_separator and line == "\n":
                return
            self.records_read += 1
            yield int(line)

    def write(self, stream, values):
        for value in values:
            stream.write(f"{value}\n")
            self.records_written += 1


def ceil_div(value, divisor):
    return (value + divisor - 1) // divisor


def count_records(source, transfers):
    with transfers.open(source, "r") as stream:
        return sum(1 for _ in transfers.values(stream))


def copy_records(source, target, transfers):
    with transfers.open(source, "r") as original, transfers.open(target, "w") as copy:
        transfers.write(copy, transfers.values(original))


def two_phase(source, destination, transfers, *, verbose=None):
    """Делит файл на две группы серий, сливает их и при необходимости вызывает verbose."""
    count = count_records(source, transfers)
    width = 1
    rounds = 0
    with TemporaryDirectory(dir=destination.parent) as temp:
        folder = Path(temp)
        left_path, right_path = folder / "left.txt", folder / "right.txt"
        output_path = folder / "merged.txt"
        current = source
        if count < 2:
            copy_records(current, output_path, transfers)
        while width < count:
            runs = ceil_div(count, width)
            # An unmatched final run goes to the right file. Keep any short run last.
            left_runs = runs // 2
            with (
                transfers.open(current, "r") as original,
                transfers.open(left_path, "w") as left,
                transfers.open(right_path, "w") as right,
            ):
                values = transfers.values(original)
                transfers.write(left, islice(values, left_runs * width))
                transfers.write(right, values)
            with (
                transfers.open(left_path, "r") as left,
                transfers.open(right_path, "r") as right,
                transfers.open(output_path, "w") as output,
            ):
                left_values, right_values = transfers.values(left), transfers.values(right)
                for _ in range(ceil_div(runs, 2)):
                    series = merge(islice(left_values, width), islice(right_values, width))
                    transfers.write(output, series)
            if verbose is not None:
                verbose(width, left_path, right_path, output_path)
            current = output_path
            width *= 2
            rounds += 1
        output_path.replace(destination)
    return rounds


def one_phase(source, destination, transfers):
    """После начального разбиения сразу распределяет слившиеся серии по двум файлам."""
    count = count_records(source, transfers)
    width = 1
    rounds = 0
    with TemporaryDirectory(dir=destination.parent) as temp:
        folder = Path(temp)
        inputs = (folder / "first-a.txt", folder / "first-b.txt")
        outputs = (folder / "second-a.txt", folder / "second-b.txt")
        with (
            transfers.open(source, "r") as original,
            transfers.open(inputs[0], "w") as first,
            transfers.open(inputs[1], "w") as second,
        ):
            streams = (first, second)
            for i, value in enumerate(transfers.values(original)):
                transfers.write(streams[i % 2], (value,))
        while width < count:
            with (
                transfers.open(inputs[0], "r") as left,
                transfers.open(inputs[1], "r") as right,
                transfers.open(outputs[0], "w") as first,
                transfers.open(outputs[1], "w") as second,
            ):
                streams = (first, second)
                left_values, right_values = transfers.values(left), transfers.values(right)
                for i in range(ceil_div(count, 2 * width)):
                    series = merge(islice(left_values, width), islice(right_values, width))
                    transfers.write(streams[i % 2], series)
            inputs, outputs = outputs, inputs
            width *= 2
            rounds += 1
        inputs[0].replace(destination)
    return rounds


def split_natural(source, paths, transfers):
    """Чередует серии между файлами и отмечает их границы пустыми строками."""
    runs = 0
    previous = None
    with (
        transfers.open(source, "r") as original,
        transfers.open(paths[0], "w") as first,
        transfers.open(paths[1], "w") as second,
    ):
        streams = (first, second)
        output = streams[0]
        for value in transfers.values(original):
            if previous is None:
                runs = 1
            elif value < previous:
                output.write("\n")
                output = streams[runs % 2]
                runs += 1
            transfers.write(output, (value,))
            previous = value
    return runs


def natural_merge(source, destination, transfers):
    """Повторяет разбиение и слияние, пока во входе не останется одна серия."""
    observed_runs = []
    with TemporaryDirectory(dir=destination.parent) as temp:
        folder = Path(temp)
        paths = (folder / "runs-a.txt", folder / "runs-b.txt")
        output_path = folder / "merged.txt"
        current = source
        while True:
            runs = split_natural(current, paths, transfers)
            observed_runs.append(runs)
            if runs <= 1:
                paths[0].replace(destination)
                return observed_runs
            with (
                transfers.open(paths[0], "r") as left,
                transfers.open(paths[1], "r") as right,
                transfers.open(output_path, "w") as output,
            ):
                for _ in range(ceil_div(runs, 2)):
                    left_values = transfers.values(left, stop_at_separator=True)
                    right_values = transfers.values(right, stop_at_separator=True)
                    transfers.write(output, merge(left_values, right_values))
            current = output_path


def replacement_selection(values, memory):
    """Выдаёт пары (номер серии, ключ), держа в куче не больше memory записей."""
    if memory < 1:
        raise ValueError("memory must be positive")
    source = iter(values)
    heap = [(0, value) for value in islice(source, memory)]
    heapify(heap)
    while heap:
        run, value = heappop(heap)
        yield run, value
        following = next(source, None)
        if following is not None:
            next_run = run + 1 if following < value else run
            heappush(heap, (next_run, following))


def fixed_runs(values, memory):
    while chunk := list(islice(values, memory)):
        chunk.sort()
        yield chunk


def replacement_runs(values, memory):
    for _, series in groupby(replacement_selection(values, memory), key=lambda item: item[0]):
        yield (value for _, value in series)


def merge_files(source, destination, memory, fan_in, transfers, *, replacement=False):
    """Формирует серии и сливает не больше fan_in файлов за раз."""
    if memory < 1 or fan_in < 2:
        raise ValueError("expected memory >= 1 and fan_in >= 2")
    rounds = 0
    with TemporaryDirectory(dir=destination.parent) as temp:
        folder = Path(temp)
        paths = []
        make_runs = replacement_runs if replacement else fixed_runs
        with transfers.open(source, "r") as original:
            values = transfers.values(original)
            for number, series in enumerate(make_runs(values, memory)):
                path = folder / f"run-{number}.txt"
                with transfers.open(path, "w") as output:
                    transfers.write(output, series)
                paths.append(path)
        initial = len(paths)
        if not paths:
            empty = folder / "empty.txt"
            with transfers.open(empty, "w"):
                pass
            paths.append(empty)
        while len(paths) > 1:
            next_paths = []
            for start in range(0, len(paths), fan_in):
                group = paths[start : start + fan_in]
                path = folder / f"round-{rounds}-{start}.txt"
                with ExitStack() as stack:
                    inputs = [stack.enter_context(transfers.open(item, "r")) for item in group]
                    output = stack.enter_context(transfers.open(path, "w"))
                    transfers.write(output, merge(*(transfers.values(stream) for stream in inputs)))
                for item in group:
                    item.unlink()
                next_paths.append(path)
            paths = next_paths
            rounds += 1
        paths[0].replace(destination)
    return initial, rounds
