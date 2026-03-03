import networkx as nx
import matplotlib.pyplot as plt
import random
import numpy as np
import math

# --- User Inputs ---
number_of_nodes = int(input("Enter the number of nodes (rooms) you want: "))
seed_used = int(input("Enter the random seed you want: "))

# --- Create Graph ---
graph = nx.Graph()
graph.add_nodes_from(range(number_of_nodes))
random.seed(seed_used)

max_connection_distance = 0.4
connection_probability = 0.8

# Initial random positions
pos = nx.spring_layout(graph, k=8, iterations=250, seed=seed_used)

# Add edges based on distance and probability
for i in range(number_of_nodes):
    for j in range(i + 1, number_of_nodes):
        dx = pos[i][0] - pos[j][0]
        dy = pos[i][1] - pos[j][1]
        dist = np.sqrt(dx*dx + dy*dy)
        if dist <= max_connection_distance and random.random() < connection_probability:
            graph.add_edge(i, j)

# Ensure all nodes are connected
for i in range(number_of_nodes):
    if graph.degree(i) == 0:
        nearest = min(
            (j for j in range(number_of_nodes) if j != i),
            key=lambda j: math.hypot(pos[i][0]-pos[j][0], pos[i][1]-pos[j][1])
        )
        graph.add_edge(i, nearest)

# Merge disconnected components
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

# Push nodes apart to avoid overlap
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

# --- Assign spawn node ---
center_x = sum(pos[i][0] for i in graph.nodes()) / number_of_nodes
center_y = sum(pos[i][1] for i in graph.nodes()) / number_of_nodes
spawn_node = min(
    graph.nodes(),
    key=lambda i: math.hypot(pos[i][0]-center_x, pos[i][1]-center_y)
)
graph.nodes[spawn_node]["type"] = "spawn"

# --- Assign levels ---
dist_from_spawn = dict(nx.shortest_path_length(graph, source=spawn_node))

# Level 1 and 2 nodes based on distance
level1_nodes = [node for node, d in dist_from_spawn.items() if 0 < d <= 2]
level2_nodes = [node for node, d in dist_from_spawn.items() if 3 <= d <= 5]

# --- Assign level 3 rooms clustered near boss ---
desired_level3_count = max(len(level1_nodes), len(level2_nodes))
boss_candidate = max(dist_from_spawn, key=lambda n: dist_from_spawn[n])

level3_nodes = set([boss_candidate])
queue = [boss_candidate]
while len(level3_nodes) < desired_level3_count and queue:
    current = queue.pop(0)
    for neighbor in graph.neighbors(current):
        if neighbor not in level3_nodes and neighbor not in [spawn_node] + level1_nodes + level2_nodes:
            level3_nodes.add(neighbor)
            queue.append(neighbor)
        if len(level3_nodes) >= desired_level3_count:
            break

# Assign levels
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
        graph.nodes[node]["level"] = 2  # smooth progression

# Boss node
graph.nodes[boss_candidate]["type"] = "boss"

# --- Assign key upgrader rooms for level 1 and 2 ---
def assign_upgrader(level_nodes):
    if not level_nodes:
        return None
    room = random.choice(level_nodes)
    graph.nodes[room]["type"] = "upgrader"
    return room

level1_upgrader = assign_upgrader(level1_nodes)
level2_upgrader = assign_upgrader(level2_nodes)

# --- Assign level 3 key upgrader before boss ---
path_to_boss = nx.shortest_path(graph, source=spawn_node, target=boss_candidate)
level3_path_rooms = [node for node in path_to_boss if node in level3_nodes and node != boss_candidate]
if level3_path_rooms:
    level3_upgrader = level3_path_rooms[-1]  # last level 3 room before boss
    graph.nodes[level3_upgrader]["type"] = "upgrader"
else:
    # fallback if no level3 room before boss exists
    neighbors = [n for n in graph.neighbors(boss_candidate) if graph.nodes[n]["level"] == 3]
    level3_upgrader = neighbors[0] if neighbors else boss_candidate
    graph.nodes[level3_upgrader]["type"] = "upgrader"

# --- Convert nodes to rooms ---
room_size = 10
rooms = {}
for node, (x, y) in pos.items():
    rooms[node] = {
        "x": x * 50,
        "y": y * 50,
        "width": room_size,
        "height": room_size,
        "type": graph.nodes[node].get("type", "normal"),
        "level": graph.nodes[node].get("level", 1)
    }

# --- Map edges to corridors ---
corridors = []
for u, v in graph.edges():
    room1 = rooms[u]
    room2 = rooms[v]
    corridors.append({
        "from": (room1["x"] + room_size/2, room1["y"] + room_size/2),
        "to": (room2["x"] + room_size/2, room2["y"] + room_size/2)
    })

# --- Draw Rooms and Corridors ---
plt.figure(figsize=(12, 12))

# Draw corridors
for c in corridors:
    plt.plot([c["from"][0], c["to"][0]], [c["from"][1], c["to"][1]], color="black", linewidth=2)

# Draw rooms with colors
for node, room in rooms.items():
    color = "lightgreen"
    if room["type"] == "spawn":
        color = "lightblue"
    elif room["type"] == "boss":
        color = "red"
    elif room["type"] == "upgrader":
        if room["level"] == 1:
            color = "pink"
        elif room["level"] == 2:
            color = "green"
        elif room["level"] == 3:
            color = "cyan"
    else:
        if room["level"] == 1:
            color = "yellow"
        elif room["level"] == 2:
            color = "orange"
        elif room["level"] == 3:
            color = "purple"

    plt.gca().add_patch(
        plt.Rectangle((room["x"], room["y"]), room["width"], room["height"], color=color)
    )
    plt.text(room["x"] + room["width"]/2, room["y"] + room["height"]/2, str(node),
             ha="center", va="center", fontsize=8, color="black")

plt.axis("equal")
plt.show()