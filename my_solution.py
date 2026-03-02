from __future__ import annotations

import argparse
from collections import defaultdict
from collections.abc import Iterator

MAX_EXACT_SCC_NODES = 20
MAX_BOUNDED_DEPTH = 64


def stream_file_lines(path: str) -> Iterator[str]:
    with open(path, "r", encoding="utf-8", errors="replace") as file_obj:
        for line in file_obj:
            yield line


def parse_line(line: str) -> tuple[str, str, str, str] | None:
    parts = line.rstrip("\n").split("|")
    if len(parts) != 4:
        return None

    source, destination, claim_id, status_code = parts
    if not source or not destination or not claim_id or not status_code:
        return None

    return source, destination, claim_id, status_code


def tarjan_scc(graph: dict[str, set[str]], nodes: set[str]) -> list[set[str]]:
    index = 0
    stack: list[str] = []
    on_stack: set[str] = set()
    indices: dict[str, int] = {}
    lowlink: dict[str, int] = {}
    components: list[set[str]] = []

    def strongconnect(node: str) -> None:
        nonlocal index
        indices[node] = index
        lowlink[node] = index
        index += 1
        stack.append(node)
        on_stack.add(node)

        for neighbor in graph.get(node, set()):
            if neighbor not in indices:
                strongconnect(neighbor)
                lowlink[node] = min(lowlink[node], lowlink[neighbor])
            elif neighbor in on_stack:
                lowlink[node] = min(lowlink[node], indices[neighbor])

        if lowlink[node] == indices[node]:
            component: set[str] = set()
            while stack:
                top = stack.pop()
                on_stack.remove(top)
                component.add(top)
                if top == node:
                    break
            components.append(component)

    for node in nodes:
        if node not in indices:
            strongconnect(node)

    return components


def longest_simple_cycle_exact(graph: dict[str, set[str]], scc: set[str]) -> int:
    best = 0
    scc_size = len(scc)

    def dfs(start: str, current: str, visited: set[str], depth: int) -> None:
        nonlocal best
        for neighbor in graph.get(current, set()):
            if neighbor not in scc:
                continue
            if neighbor == start:
                best = max(best, depth + 1)
                continue
            if neighbor in visited:
                continue
            if depth + 1 >= scc_size:
                continue
            visited.add(neighbor)
            dfs(start, neighbor, visited, depth + 1)
            visited.remove(neighbor)

    for start in scc:
        visited = {start}
        dfs(start, start, visited, 0)

    return best


def longest_simple_cycle_bounded(
    graph: dict[str, set[str]], scc: set[str], max_depth: int = MAX_BOUNDED_DEPTH
) -> int:
    best = 0
    cutoff = min(len(scc), max_depth)

    def dfs(start: str, current: str, visited: set[str], depth: int) -> None:
        nonlocal best
        for neighbor in graph.get(current, set()):
            if neighbor not in scc:
                continue
            if neighbor == start:
                best = max(best, depth + 1)
                continue
            if neighbor in visited:
                continue
            if depth + 1 >= cutoff:
                continue
            visited.add(neighbor)
            dfs(start, neighbor, visited, depth + 1)
            visited.remove(neighbor)

    for start in scc:
        visited = {start}
        dfs(start, start, visited, 0)

    return best


def longest_cycle_in_graph(graph: dict[str, set[str]]) -> int:
    if not graph:
        return 0

    nodes: set[str] = set(graph.keys())
    for destinations in graph.values():
        nodes.update(destinations)

    best = 0
    for scc in tarjan_scc(graph, nodes):
        if len(scc) == 1:
            node = next(iter(scc))
            if node in graph.get(node, set()):
                best = max(best, 1)
            continue

        if len(scc) <= MAX_EXACT_SCC_NODES:
            cycle_len = longest_simple_cycle_exact(graph, scc)
        else:
            cycle_len = longest_simple_cycle_bounded(graph, scc)
        best = max(best, cycle_len)

    return best


def evaluate_claim_status_graphs(
    status_graphs: dict[str, dict[str, set[str]]],
) -> tuple[str, int] | None:
    best_status = ""
    best_length = 0

    for status_code, graph in status_graphs.items():
        cycle_length = longest_cycle_in_graph(graph)
        if cycle_length > best_length:
            best_length = cycle_length
            best_status = status_code

    if best_length == 0:
        return None

    return best_status, best_length


def analyze_stream(lines: Iterator[str]) -> tuple[str, str, str]:
    best_claim = "NA"
    best_status = "NA"
    best_cycle_length = 0

    current_claim: str | None = None
    status_graphs: dict[str, dict[str, set[str]]] = {}

    def flush_current_claim() -> None:
        nonlocal best_claim, best_status, best_cycle_length, current_claim

        if current_claim is None:
            return

        result = evaluate_claim_status_graphs(status_graphs)
        if result is None:
            return

        status_code, cycle_length = result
        if cycle_length > best_cycle_length:
            best_claim = current_claim
            best_status = status_code
            best_cycle_length = cycle_length

    for line in lines:
        parsed = parse_line(line)
        if parsed is None:
            continue

        source, destination, claim_id, status_code = parsed

        if current_claim is None:
            current_claim = claim_id
        elif claim_id != current_claim:
            flush_current_claim()
            current_claim = claim_id
            status_graphs = {}

        if status_code not in status_graphs:
            status_graphs[status_code] = defaultdict(set)

        status_graphs[status_code][source].add(destination)

    flush_current_claim()

    return best_claim, best_status, str(best_cycle_length)


def format_output(values: tuple[str, str, str]) -> str:
    return ",".join(values)


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="my_solution.py",
        description="Stream a text file, analyze it, and print three values.",
    )
    parser.add_argument("input_file", help="Path to the input text file.")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    lines = stream_file_lines(args.input_file)
    values = analyze_stream(lines)
    print(format_output(values))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
