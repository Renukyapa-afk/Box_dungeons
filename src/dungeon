import pygame
import networkx as nx
import math

class Dungeon:
    def __init__(self, graph, rooms, corridors):
        self.graph = graph
        self.rooms = rooms
        self.corridors = corridors

    def draw(self, screen):
        # Draw corridors first
        for c in self.corridors:
            pygame.draw.line(screen, (200,200,200), 
                             (c['from'][0], c['from'][1]), 
                             (c['to'][0], c['to'][1]), 4)
        # Draw rooms
        for node, room in self.rooms.items():
            rect = pygame.Rect(room['x'], room['y'], room['width'], room['height'])
            color = (144,238,144) # default level color
            if room['type'] == 'spawn':
                color = (173,216,230)
            elif room['type'] == 'boss':
                color = (255,0,0)
            elif room['type'] == 'upgrader':
                # different shade based on level
                if room['level'] == 1:
                    color = (255,215,0)
                elif room['level'] == 2:
                    color = (255,140,0)
                elif room['level'] == 3:
                    color = (128,0,128)
            pygame.draw.rect(screen, color, rect)