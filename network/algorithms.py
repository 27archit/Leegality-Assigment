import heapq
from collections import defaultdict

from network.models import Edge


def find_shortest_path(source: str, destination: str) -> tuple[float, list[str]] | None:
    graph: dict[str, list[tuple[str, float]]] = defaultdict(list)

    for edge in Edge.objects.select_related("source", "destination").all():
        graph[edge.source.name].append((edge.destination.name, edge.latency))

    queue: list[tuple[float, str, list[str]]] = [(0.0, source, [source])]
    best_costs: dict[str, float] = {source: 0.0}

    while queue:
        total_latency, current_node, path = heapq.heappop(queue)

        if current_node == destination:
            return total_latency, path

        if total_latency > best_costs.get(current_node, float("inf")):
            continue

        for next_node, edge_latency in graph.get(current_node, []):
            new_latency = total_latency + edge_latency
            if new_latency < best_costs.get(next_node, float("inf")):
                best_costs[next_node] = new_latency
                heapq.heappush(queue, (new_latency, next_node, [*path, next_node]))

    return None
