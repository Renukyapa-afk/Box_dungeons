import networkx as nx
import random
import numpy as np
import math
from scipy.spatial import Delaunay


def generate_level(number_of_nodes=25, seed_used=111121420):

    graph = nx.Graph()
    graph.add_nodes_from(range(number_of_nodes))

    random.seed(seed_used)
    np.random.seed(seed_used)

    # ---------- RANDOM POSITIONS ----------
    pos = {i: np.random.rand(2) for i in graph.nodes()}

    # ---------- DELAUNAY TRIANGULATION ----------
    points = np.array([pos[i] for i in graph.nodes()])
    tri = Delaunay(points)

    candidate_edges = set()
    for simplex in tri.simplices:
        a, b, c = simplex
        candidate_edges.add(tuple(sorted((a, b))))
        candidate_edges.add(tuple(sorted((b, c))))
        candidate_edges.add(tuple(sorted((c, a))))

    # ---------- BUILD SPARSE GRAPH ----------
    temp_graph = nx.Graph()
    temp_graph.add_nodes_from(graph.nodes())
    temp_graph.add_edges_from(candidate_edges)

    mst = nx.minimum_spanning_tree(temp_graph)
    graph.add_edges_from(mst.edges())

    # Optional: Add a few extra edges for loops
    extra_edges = int(number_of_nodes * 0.1)
    for edge in candidate_edges:
        if extra_edges <= 0:
            break
        if not graph.has_edge(*edge) and random.random() < 0.15:
            graph.add_edge(*edge)
            extra_edges -= 1

    # ---------- SPRING LAYOUT ----------
    pos = nx.spring_layout(graph, seed=seed_used, k=1.5, iterations=250)

    # ---------- SPAWN NODE ----------
    center_x = sum(pos[i][0] for i in graph.nodes()) / number_of_nodes
    center_y = sum(pos[i][1] for i in graph.nodes()) / number_of_nodes

    spawn_node = min(
        graph.nodes(),
        key=lambda i: math.hypot(pos[i][0] - center_x, pos[i][1] - center_y)
    )

    graph.nodes[spawn_node]["type"] = "spawn"

    # ---------- LEVEL ASSIGNMENT ----------
    dist_from_spawn = dict(nx.shortest_path_length(graph, source=spawn_node))
    max_dist = max(dist_from_spawn.values())

    for node, d in dist_from_spawn.items():
        if node == spawn_node:
            graph.nodes[node]["level"] = 0
        elif d <= max_dist * 0.33:
            graph.nodes[node]["level"] = 1
        elif d <= max_dist * 0.66:
            graph.nodes[node]["level"] = 2
        else:
            graph.nodes[node]["level"] = 3

    level1_nodes = [n for n in graph.nodes() if graph.nodes[n]["level"] == 1]
    level2_nodes = [n for n in graph.nodes() if graph.nodes[n]["level"] == 2]
    level3_nodes = [n for n in graph.nodes() if graph.nodes[n]["level"] == 3]

    # ---------- BOSS NODE ----------
    boss_candidate = max(dist_from_spawn, key=lambda n: dist_from_spawn[n])
    graph.nodes[boss_candidate]["type"] = "boss"

    # ---------- UPGRADERS ----------
    def assign_upgrader(nodes):
        valid = [n for n in nodes if graph.nodes[n].get("type") not in ["spawn", "boss"]]
        if not valid:
            return None
        room = random.choice(valid)
        graph.nodes[room]["type"] = "upgrader"
        return room

    assign_upgrader(level1_nodes)
    assign_upgrader(level2_nodes)

    path = nx.shortest_path(graph, source=spawn_node, target=boss_candidate)
    level3_path = [n for n in path if n in level3_nodes and n != boss_candidate]

    if level3_path:
        graph.nodes[level3_path[-1]]["type"] = "upgrader"

    # ---------- CLUSTERING PHYSICS ----------
    radius = 1
    cluster_strength = 0.01
    repel_strength = 0.02

    for _ in range(200):
        for i in range(number_of_nodes):
            for j in range(i + 1, number_of_nodes):

                dx = pos[i][0] - pos[j][0]
                dy = pos[i][1] - pos[j][1]
                dist = np.sqrt(dx * dx + dy * dy)

                if dist == 0:
                    continue

                type_i = graph.nodes[i].get("type", "normal")
                type_j = graph.nodes[j].get("type", "normal")

                if dist < radius:
                    push = (radius - dist) / 2
                    pos[i][0] += dx / dist * push
                    pos[i][1] += dy / dist * push
                    pos[j][0] -= dx / dist * push
                    pos[j][1] -= dy / dist * push

                if type_i == type_j:
                    pos[i][0] -= dx * cluster_strength
                    pos[i][1] -= dy * cluster_strength
                    pos[j][0] += dx * cluster_strength
                    pos[j][1] += dy * cluster_strength
                else:
                    pos[i][0] += dx * repel_strength * 0.1
                    pos[i][1] += dy * repel_strength * 0.1
                    pos[j][0] -= dx * repel_strength * 0.1
                    pos[j][1] -= dy * repel_strength * 0.1

    # ---------- CONVERT TO ROOMS ----------
    room_size = 20
    rooms = {}

    xs = [pos[i][0] for i in graph.nodes()]
    ys = [pos[i][1] for i in graph.nodes()]

    min_x, max_x = min(xs), max(xs)
    min_y, max_y = min(ys), max(ys)

    SCREEN_WIDTH = 400
    SCREEN_HEIGHT = 300
    PADDING = 40

    for node, (x, y) in pos.items():
        norm_x = (x - min_x) / (max_x - min_x)
        norm_y = (y - min_y) / (max_y - min_y)

        screen_x = PADDING + norm_x * (SCREEN_WIDTH - 2 * PADDING)
        screen_y = PADDING + norm_y * (SCREEN_HEIGHT - 2 * PADDING)

        rooms[node] = {
            "x": screen_x,
            "y": screen_y,
            "width": room_size,
            "height": room_size,
            "type": graph.nodes[node].get("type", "normal"),
            "level": graph.nodes[node].get("level", 1)
        }

    # ---------- CORRIDORS ----------
    corridors = []
    for u, v in graph.edges():
        room1 = rooms[u]
        room2 = rooms[v]

        corridors.append({
            "from": (room1["x"] + room_size / 2, room1["y"] + room_size / 2),
            "to": (room2["x"] + room_size / 2, room2["y"] + room_size / 2)
        })
 return graph, rooms, corridors