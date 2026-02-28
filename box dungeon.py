import pygame

pygame.init()

screen = pygame.display.set_mode((400, 300))
pygame.display.set_caption("Box Dungeon")

running = True
while running:
  for event in pygame.event.get():
    if event.type == pygame.QUIT:
      running = False
  
pygame.quit()


print("bobs")
print("and")
print("tits")
print("beans")
print("nuts")