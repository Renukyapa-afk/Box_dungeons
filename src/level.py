import networkx as nx
import random
import numpy as np
import math


def generate_level(number_of_nodes=25, seed_used=42):

    graph = nx.Graph()
    graph.add_nodes_from(range(number_of_nodes))
    random.seed(seed_used)

    max_connection_distance = 0.4
    connection_probability = 0.8

    pos = nx.spring_layout(graph, k=8, iterations=250, seed=seed_used)

    # Add edges
    for i in range(number_of_nodes):
        for j in range(i + 1, number_of_nodes):
            dx = pos[i][0] - pos[j][0]
            dy = pos[i][1] - pos[j][1]
            dist = np.sqrt(dx*dx + dy*dy)
            if dist <= max_connection_distance and random.random() < connection_probability:
                graph.add_edge(i, j)

    # Ensure no isolated nodes
    for i in range(number_of_nodes):
        if graph.degree(i) == 0:
            nearest = min(
                (j for j in range(number_of_nodes) if j != i),
                key=lambda j: math.hypot(pos[i][0]-pos[j][0], pos[i][1]-pos[j][1])
            )
            graph.add_edge(i, nearest)

    # Merge components
    components = list(nx.connected_components(graph))
    while len(components) > 1:
        comp_a = components[0]
        comp_b = components[1]
        min_dist = float("inf")
        best_pair = None
        for u in comp_a:
            for v in comp_b:
                dx = pos[u][0] - pos[v][0]
                dy = pos[u][1] - pos[v][1]
                dist = math.hypot(dx, dy)
                if dist < min_dist:
                    min_dist = dist
                    best_pair = (u, v)
        graph.add_edge(*best_pair)
        components = list(nx.connected_components(graph))

    # Push apart
    radius = 1
    for _ in range(200):
        for i in range(number_of_nodes):
            for j in range(i+1, number_of_nodes):
                dx = pos[i][0] - pos[j][0]
                dy = pos[i][1] - pos[j][1]
                dist = np.sqrt(dx*dx + dy*dy)
                if dist < radius and dist != 0:
                    push = (radius - dist)/2
                    pos[i][0] += dx/dist * push
                    pos[i][1] += dy/dist * push
                    pos[j][0] -= dx/dist * push
                    pos[j][1] -= dy/dist * push

    # -------- SPAWN --------
    center_x = sum(pos[i][0] for i in graph.nodes()) / number_of_nodes
    center_y = sum(pos[i][1] for i in graph.nodes()) / number_of_nodes

    spawn_node = min(
        graph.nodes(),
        key=lambda i: math.hypot(pos[i][0]-center_x, pos[i][1]-center_y)
    )

    graph.nodes[spawn_node]["type"] = "spawn"

    # -------- LEVELS --------
    dist_from_spawn = dict(nx.shortest_path_length(graph, source=spawn_node))

    level1_nodes = [n for n, d in dist_from_spawn.items() if 0 < d <= 2]
    level2_nodes = [n for n, d in dist_from_spawn.items() if 3 <= d <= 5]

    boss_candidate = max(dist_from_spawn, key=lambda n: dist_from_spawn[n])

    # Cluster level 3 near boss
    desired_level3_count = max(len(level1_nodes), len(level2_nodes))
    level3_nodes = {boss_candidate}
    queue = [boss_candidate]

    while len(level3_nodes) < desired_level3_count and queue:
        current = queue.pop(0)
        for neighbor in graph.neighbors(current):
            if neighbor not in level3_nodes and neighbor not in [spawn_node] + level1_nodes + level2_nodes:
                level3_nodes.add(neighbor)
                queue.append(neighbor)
            if len(level3_nodes) >= desired_level3_count:
                break

    for node in graph.nodes():
        if node == spawn_node:
            graph.nodes[node]["level"] = 0
        elif node in level1_nodes:
            graph.nodes[node]["level"] = 1
        elif node in level2_nodes:
            graph.nodes[node]["level"] = 2
        elif node in level3_nodes:
            graph.nodes[node]["level"] = 3
        else:
            graph.nodes[node]["level"] = 2

    graph.nodes[boss_candidate]["type"] = "boss"

    # -------- UPGRADERS --------
    def assign_upgrader(nodes):
        if not nodes:
            return None
        room = random.choice(nodes)
        graph.nodes[room]["type"] = "upgrader"
        return room

    assign_upgrader(level1_nodes)
    assign_upgrader(level2_nodes)

    # Level 3 upgrader before boss
    path = nx.shortest_path(graph, source=spawn_node, target=boss_candidate)
    level3_path = [n for n in path if n in level3_nodes and n != boss_candidate]
    if level3_path:
        graph.nodes[level3_path[-1]]["type"] = "upgrader"

    # -------- CONVERT TO ROOMS --------
    room_size = 20
    rooms = {}

    # Get min/max bounds of layout
    xs = [pos[i][0] for i in graph.nodes()]
    ys = [pos[i][1] for i in graph.nodes()]

    min_x, max_x = min(xs), max(xs)
    min_y, max_y = min(ys), max(ys)

    # Screen size (match main.py)
    SCREEN_WIDTH = 400
    SCREEN_HEIGHT = 300
    PADDING = 40

    for node, (x, y) in pos.items():

        # Normalize to 0–1
        norm_x = (x - min_x) / (max_x - min_x)
        norm_y = (y - min_y) / (max_y - min_y)

        # Scale to screen size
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
    corridors = []
    for u, v in graph.edges():
        room1 = rooms[u]
        room2 = rooms[v]
        corridors.append({
            "from": (room1["x"] + room_size/2, room1["y"] + room_size/2),
            "to": (room2["x"] + room_size/2, room2["y"] + room_size/2)
        })

    return graph, rooms, corridors