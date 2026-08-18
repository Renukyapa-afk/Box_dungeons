import pygame
import networkx as nx
import math
import random
import matplotlib.pyplot as plt

# ----------------------------
# SEED INPUT (NEW)
# ----------------------------
seed_input = input("Enter seed (leave blank for random): ")

if seed_input.strip() != "":
    random.seed(int(seed_input))

# ----------------------------
# GRAPH
# ----------------------------
N = random.randint(20, 30)
G = nx.random_labeled_tree(N)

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
    global x_counter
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

# scale layout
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
# UPGRADES (SEPARATE COLORS)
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
# RECTANGLE OVERLAP RESOLUTION 🔥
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
# DRAW
# ----------------------------
fig, ax = plt.subplots()

# edges
for u, v in G.edges:
    ax.plot(
        [rooms[u]["x"], rooms[v]["x"]],
        [rooms[u]["y"], rooms[v]["y"]],
        color="black"
    )

# nodes
for n, r in rooms.items():

    # difficulty colors
    if r["difficulty"] == 1:
        color = "lightblue"
    elif r["difficulty"] == 2:
        color = "orange"
    else:
        color = "gold"

    # special overrides
    if r["type"] == "spawn":
        color = "green"
    elif r["type"] == "boss":
        color = "red"
    elif r["type"] == "upgrade_1":
        color = "blue"
    elif r["type"] == "upgrade_2":
        color = "purple"
    elif r["type"] == "upgrade_3":
        color = "brown"

    rect = plt.Rectangle(
        (r["x"] - r["w"]/2, r["y"] - r["h"]/2),
        r["w"], r["h"],
        facecolor=color,
        edgecolor="black"
    )
    ax.add_patch(rect)

    ax.text(r["x"], r["y"], str(n), ha="center", va="center", fontsize=7)

ax.set_aspect("equal")
plt.title(f"Planar Dungeon | Seed: {seed_input if seed_input else 'Random'}")
plt.show()

print("this is a test change to see if zac has access")

# class Dungeon:
#     def __init__(self, graph, rooms, corridors):
#         self.graph = graph
#         self.rooms = rooms
#         self.corridors = corridors

#         # Base colour for each level
#         self.level_colors = {
#             1: (0, 200, 0),      # green
#             2: (0, 120, 255),    # blue
#             3: (160, 0, 200)     # purple
#         }

#         # Upgrader colours for each level
#         self.upgrader_colors = {
#             1: (255, 230, 0),    # yellow
#             2: (255, 140, 0),    # orange
#             3: (255, 80, 160)    # pink
#         }

#     def draw(self, screen):

#         # Draw corridors
#         for c in self.corridors:
#             pygame.draw.line(
#                 screen,
#                 (180,180,180),
#                 (c['from'][0], c['from'][1]),
#                 (c['to'][0], c['to'][1]),
#                 4
#             )

#         # Draw rooms
#         for node, room in self.rooms.items():

#             rect = pygame.Rect(room['x'], room['y'], room['width'], room['height'])

#             if room['type'] == 'spawn':
#                 color = (80, 200, 255)  # cyan

#             elif room['type'] == 'boss':
#                 color = (220, 40, 40)   # red

#             elif room['type'] == 'upgrader':
#                 color = self.upgrader_colors.get(room['level'], (255,255,255))

#             else:
#                 color = self.level_colors.get(room['level'], (200,200,200))

#             pygame.draw.rect(screen, color, rect)
#             pygame.draw.rect(screen, (0,0,0), rect, 2)  # outline