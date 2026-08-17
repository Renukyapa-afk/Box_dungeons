import networkx as nx
import random
import math


def generate_level(number_of_nodes=30, seed_used=None):

    # ----------------------------
    # SEED
    # ----------------------------
    if seed_used is not None:
        random.seed(seed_used)

    # ----------------------------
    # GRAPH
    # ----------------------------
    G = nx.random_labeled_tree(number_of_nodes)

    # ----------------------------
    # SPAWN
    # ----------------------------
    spawn = random.choice(list(G.nodes))
    T = nx.bfs_tree(G, spawn)

    # ----------------------------
    # TREE LAYOUT (NO CROSSINGS)
    # ----------------------------
    pos = {}
    x_counter = 0

    def layout(node, depth=0):
        nonlocal x_counter
        children = list(T.successors(node))

        if not children:
            pos[node] = (x_counter, -depth)
            x_counter += 1
        else:
            xs = []
            for c in children:
                layout(c, depth + 1)
                xs.append(pos[c][0])
            pos[node] = (sum(xs) / len(xs), -depth)

    layout(spawn)

    for n in pos:
        x, y = pos[n]
        pos[n] = (x * 4, y * 6)

    # ----------------------------
    # ROOM DATA
    # ----------------------------
    rooms = {}
    for n in G.nodes:
        rooms[n] = {
            "x": pos[n][0],
            "y": pos[n][1],
            "w": random.uniform(2, 5),
            "h": random.uniform(2, 5),
            "type": "normal",
            "difficulty": 1
        }

    # ----------------------------
    # DISTANCE / LEVELS
    # ----------------------------
    dist = nx.single_source_shortest_path_length(G, spawn)
    max_dist = max(dist.values())

    levels = {1: [], 2: [], 3: []}

    for n, d in dist.items():
        if d < max_dist / 3:
            lvl = 1
        elif d < 2 * max_dist / 3:
            lvl = 2
        else:
            lvl = 3

        rooms[n]["difficulty"] = lvl
        levels[lvl].append(n)

    rooms[spawn]["type"] = "spawn"

    # ----------------------------
    # BOSS
    # ----------------------------
    leaves = [n for n in G.nodes if G.degree[n] == 1 and n != spawn]
    boss = max(leaves, key=lambda n: dist[n])
    rooms[boss]["type"] = "boss"

    # ----------------------------
    # UPGRADES
    # ----------------------------
    def farthest(nodes):
        return max(nodes, key=lambda n: dist[n])

    u1 = farthest(levels[1]) if levels[1] else None
    u2 = farthest(levels[2]) if levels[2] else None
    lvl3 = [n for n in levels[3] if n != boss]
    u3 = farthest(lvl3) if lvl3 else None

    if u1: rooms[u1]["type"] = "upgrade_1"
    if u2: rooms[u2]["type"] = "upgrade_2"
    if u3: rooms[u3]["type"] = "upgrade_3"

    # ----------------------------
    # RECTANGLE OVERLAP RESOLUTION
    # ----------------------------
    def resolve_overlaps(iterations=200):
        for _ in range(iterations):
            moved = False

            for i in G.nodes:
                for j in G.nodes:
                    if i >= j:
                        continue

                    dx = rooms[j]["x"] - rooms[i]["x"]
                    dy = rooms[j]["y"] - rooms[i]["y"]

                    overlap_x = (rooms[i]["w"] + rooms[j]["w"]) / 2 - abs(dx)
                    overlap_y = (rooms[i]["h"] + rooms[j]["h"]) / 2 - abs(dy)

                    if overlap_x > 0 and overlap_y > 0:
                        moved = True

                        if overlap_x < overlap_y:
                            shift = overlap_x / 2 + 0.1
                            rooms[i]["x"] -= math.copysign(shift, dx)
                            rooms[j]["x"] += math.copysign(shift, dx)
                        else:
                            shift = overlap_y / 2 + 0.1
                            rooms[i]["y"] -= math.copysign(shift, dy)
                            rooms[j]["y"] += math.copysign(shift, dy)

            if not moved:
                break

    resolve_overlaps()

    # ----------------------------
    # CORRIDORS
    # ----------------------------
    corridors = []
    for u, v in G.edges:
        corridors.append({
            "from": (rooms[u]["x"], rooms[u]["y"]),
            "to":   (rooms[v]["x"], rooms[v]["y"])
        })

    return G, rooms, corridors

