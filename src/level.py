import networkx as nx
import matplotlib.pyplot as plt
import random
import numpy as np
import math

graph = nx.Graph()


number_of_nodes = int(input("enter the number of nodes that you want: "))
seed_used = int(input("what seed do you want: "))

graph.add_nodes_from(range(number_of_nodes))
random.seed(seed_used)
max_connection_distance = 0.4
probability = 0.8


pos = nx.spring_layout(graph, k=8, iterations= 250, seed = seed_used)  # spreads nodes out and then k pull them in larger k more spread out


for i in range(number_of_nodes):
    for j in range(i + 1, number_of_nodes):
        dx = pos[i][0] - pos[j][0]
        dy = pos[i][1] - pos[j][1]
        dist = np.sqrt(dx*dx + dy*dy)

        if dist <= max_connection_distance:
            if random.random() < probability:
                graph.add_edge(i, j)

for i in range(number_of_nodes):
    if graph.degree(i) == 0:
        # find nearest node
        nearest = min(
            (j for j in range(number_of_nodes) if j != i),
            key=lambda j: math.hypot(
                pos[i][0] - pos[j][0],
                pos[i][1] - pos[j][1]
            )
        )
        graph.add_edge(i, nearest)


components = list(nx.connected_components(graph))

while len(components) > 1:
    comp_a = components[0]
    comp_b = components[1]

    # find closest pair of nodes between the two components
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

    # connect the two components
    graph.add_edge(*best_pair)

    # recompute components
    components = list(nx.connected_components(graph))


radius = 1
for z in range(200):
      for i in range(number_of_nodes):
        for j in range(i+1, number_of_nodes):
            dx = pos[i][0] - pos[j][0]
            dy = pos[i][1] - pos[j][1]
            dist = np.sqrt(dx*dx + dy*dy)
            if dist < radius and dist != 0:
                # push nodes apart
                push = (radius - dist)/2
                pos[i][0] += dx/dist * push
                pos[i][1] += dy/dist * push
                pos[j][0] -= dx/dist * push
                pos[j][1] -= dy/dist * push
3

center_x = sum(pos[i][0] for i in graph.nodes()) / number_of_nodes
center_y = sum(pos[i][1] for i in graph.nodes()) / number_of_nodes

spawn_node = min(
    graph.nodes(),
    key=lambda i: math.hypot(pos[i][0]-center_x, pos[i][1]-center_y)
)
graph.nodes[spawn_node]["type"] = "spawn"


dist_from_spawn = dict(nx.shortest_path_length(graph, source=spawn_node))


for node, d in dist_from_spawn.items():
    if node == spawn_node:
        graph.nodes[node]["level"] = 0
    elif d <= 2:
        graph.nodes[node]["level"] = 1
    elif d <= 5:
        graph.nodes[node]["level"] = 2
    else:
        graph.nodes[node]["level"] = 3


boss_node = max(dist_from_spawn, key=lambda n: dist_from_spawn[n])
graph.nodes[boss_node]["type"] = "boss"

colors = []
for node in graph.nodes():
    if graph.nodes[node].get("type") == "spawn":
        colors.append("blue")
    elif graph.nodes[node].get("type") == "boss":
        colors.append("red")
    else:
        lvl = graph.nodes[node].get("level", 1)
        colors.append(["lightgreen","yellow","orange","purple"][min(lvl-1,3)])










nx.draw(graph, pos, with_labels=True, node_size=1600, node_color= "lightgreen")
plt.show()








#for i in range(number_of_nodes - 1):
#    graph.add_edge(nodes[i], nodes[i+1])


#for i in range(number_of_nodes):
#    for j in range(i+1, number_of_nodes):
#        if random.random() < probability:
#            graph.add_edge(i, j)

#graph = nx.random_labeled_tree(number_of_nodes, seed=seed_used)  # always planar







#graph.add_nodes_from([1,2,3,4,5,6,7,8])
#graph.add_edges_from([(1,2), (2,3), (3,4), (4,5), (5,6), (2,7), (2,8)])

#print('Number of nodes:', graph.number_of_nodes())
#print('Number of edges:', graph.number_of_edges())
#print('List of nodes:', list(graph.nodes()))
#print('List of edges:', list(graph.edges()))

#root_node = 1
#edges_bfs = nx.bfs_edges(graph, root_node)
#nodes_bfs = [root_node] + [v for u, v in edges_bfs]
#print('Nodes in BFS:', nodes_bfs)

#nx.draw(graph, with_labels=True)
#plt.show()

