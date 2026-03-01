import networkx as nx
import matplotlib.pyplot as plt

graph = nx.Graph()


number_of_nodes = int(input("enter the number of nodes that you want: "))
seed_used = int(input("what seed do you want: "))
graph.add_nodes_from(range(number_of_nodes))
print(graph.nodes)
pos = nx.spring_layout(graph, k=.5, iterations= 50, seed = seed_used)  # spreads nodes out and then k pull them in larger k more spread out

nx.draw(graph, pos, with_labels=True, node_size=1600)
plt.show()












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

