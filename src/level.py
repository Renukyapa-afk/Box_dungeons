import networkx as nx
import random
import numpy as np
import math








































# def generate_level(number_of_nodes=25, seed_used=220):
#     # --- FIX SEED FOR CONSISTENCY + REPRODUCIBILITY ---
#     seed = seed_used % (2**32)
#     random.seed(seed)
#     np.random.seed(seed)

#     # --- CREATE GRAPH ---
#     graph = nx.Graph()
#     graph.add_nodes_from(range(number_of_nodes))

#     # Initial dummy positions (fully controlled by seed)
#     pos_dummy = {i: np.random.rand(2) for i in graph.nodes()}
#     max_connection_distance = 0.15      # slightly larger → more natural clusters
#     connection_probability = 0.0015      # INCREASED from 0.02 → much more variety between seeds!

#     # Add random edges (now noticeably different per seed)
#     for i in range(number_of_nodes):
#         for j in range(i + 1, number_of_nodes):
#             dx = pos_dummy[i][0] - pos_dummy[j][0]
#             dy = pos_dummy[i][1] - pos_dummy[j][1]
#             dist = np.sqrt(dx*dx + dy*dy)
#             if dist <= max_connection_distance and random.random() < connection_probability:
#                 graph.add_edge(i, j)

#     # Ensure no isolated nodes (nearest now uses different dummy positions → different edges)
#     for i in range(number_of_nodes):
#         if graph.degree(i) == 0:
#             nearest = min(
#                 (j for j in range(number_of_nodes) if j != i),
#                 key=lambda j: math.hypot(pos_dummy[i][0]-pos_dummy[j][0], pos_dummy[i][1]-pos_dummy[j][1])
#             )
#             graph.add_edge(i, nearest)

#     # Merge disconnected components (different dummy pos → different merge order/edges)
#     components = list(nx.connected_components(graph))
#     while len(components) > 1:
#         comp_a = components[0]
#         comp_b = components[1]
#         min_dist = float("inf")
#         best_pair = None
#         for u in comp_a:
#             for v in comp_b:
#                 dx = pos_dummy[u][0] - pos_dummy[v][0]
#                 dy = pos_dummy[u][1] - pos_dummy[v][1]
#                 dist = math.hypot(dx, dy)
#                 if dist < min_dist:
#                     min_dist = dist
#                     best_pair = (u, v)
#         graph.add_edge(*best_pair)
#         components = list(nx.connected_components(graph))

#     # --- SPRING LAYOUT WITH SEED + INITIAL POSITIONS (this was already good) ---
#     pos = nx.spring_layout(graph, k=8, iterations=250, seed=seed, pos=pos_dummy)

#     # --- PUSH APART PHYSICS (deterministic once layout starts) ---
#     radius = 4.2
#     for _ in range(200):
#         for i in range(number_of_nodes):
#             for j in range(i + 1, number_of_nodes):
#                 dx = pos[i][0] - pos[j][0]
#                 dy = pos[i][1] - pos[j][1]
#                 dist = np.sqrt(dx*dx + dy*dy)
#                 if dist < radius and dist > 1e-8:
#                     push = (radius - dist) / 2
#                     pos[i][0] += dx / dist * push
#                     pos[i][1] += dy / dist * push
#                     pos[j][0] -= dx / dist * push
#                     pos[j][1] -= dy / dist * push

#     # --- LARGER JITTER (still tiny visually but guaranteed different per seed) ---
#     for i in pos:
#         pos[i][0] += (np.random.rand() - 0.5) * 0.01   # bigger than 1e-6 so even after norm it's different
#         pos[i][1] += (np.random.rand() - 0.5) * 0.01

#     # --- SPAWN ROOM ---
#     center_x = sum(pos[i][0] for i in graph.nodes()) / number_of_nodes
#     center_y = sum(pos[i][1] for i in graph.nodes()) / number_of_nodes
#     spawn_node = min(
#         graph.nodes(),
#         key=lambda i: math.hypot(pos[i][0]-center_x, pos[i][1]-center_y)
#     )
#     graph.nodes[spawn_node]["type"] = "spawn"

#     # --- LEVEL ASSIGNMENT ---
#     dist_from_spawn = dict(nx.shortest_path_length(graph, source=spawn_node))
#     max_dist = max(dist_from_spawn.values())
#     for node, d in dist_from_spawn.items():
#         if node == spawn_node:
#             graph.nodes[node]["level"] = 0
#         elif d <= max_dist * 0.33:
#             graph.nodes[node]["level"] = 1
#         elif d <= max_dist * 0.66:
#             graph.nodes[node]["level"] = 2
#         else:
#             graph.nodes[node]["level"] = 3

#     level1_nodes = [n for n in graph.nodes() if graph.nodes[n]["level"] == 1]
#     level2_nodes = [n for n in graph.nodes() if graph.nodes[n]["level"] == 2]
#     level3_nodes = [n for n in graph.nodes() if graph.nodes[n]["level"] == 3]

#     # --- BOSS ROOM ---
#     boss_candidate = max(dist_from_spawn, key=lambda n: dist_from_spawn[n])
#     graph.nodes[boss_candidate]["type"] = "boss"

#     # --- UPGRADERS ---
#     def assign_upgrader(nodes):
#         valid = [n for n in nodes if graph.nodes[n].get("type") not in ["spawn", "boss"]]
#         if not valid:
#             return None
#         room = random.choice(valid)          # fully seeded
#         graph.nodes[room]["type"] = "upgrader"
#         return room

#     assign_upgrader(level1_nodes)
#     assign_upgrader(level2_nodes)
#     path = nx.shortest_path(graph, source=spawn_node, target=boss_candidate)
#     level3_path = [n for n in path if n in level3_nodes and n != boss_candidate]
#     if level3_path:
#         graph.nodes[level3_path[-1]]["type"] = "upgrader"

#     # --- CONVERT TO ROOMS (safe against degenerate cases) ---
#     room_size = 20
#     rooms = {}
#     xs = [pos[i][0] for i in graph.nodes()]
#     ys = [pos[i][1] for i in graph.nodes()]
#     min_x, max_x = min(xs), max(xs)
#     min_y, max_y = min(ys), max(ys)
#     SCREEN_WIDTH = 400
#     SCREEN_HEIGHT = 300
#     PADDING = 40

#     denom_x = max_x - min_x if max_x > min_x else 1
#     denom_y = max_y - min_y if max_y > min_y else 1

#     for node, arr in pos.items():
#         x, y = arr
#         norm_x = (x - min_x) / denom_x
#         norm_y = (y - min_y) / denom_y
#         screen_x = PADDING + norm_x * (SCREEN_WIDTH - 2 * PADDING)
#         screen_y = PADDING + norm_y * (SCREEN_HEIGHT - 2 * PADDING)
#         rooms[node] = {
#             "x": screen_x,
#             "y": screen_y,
#             "width": room_size,
#             "height": room_size,
#             "type": graph.nodes[node].get("type", "normal"),
#             "level": graph.nodes[node].get("level", 1)
#         }

#     # --- CORRIDORS ---
#     corridors = []
#     for u, v in graph.edges():
#         room1 = rooms[u]
#         room2 = rooms[v]
#         corridors.append({
#             "from": (room1["x"] + room_size/2, room1["y"] + room_size/2),
#             "to": (room2["x"] + room_size/2, room2["y"] + room_size/2)
#         })

#     return graph, rooms, corridors

