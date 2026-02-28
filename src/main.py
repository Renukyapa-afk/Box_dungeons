import pygame

pygame.init()

screen = pygame.display.set_mode((400, 300))
pygame.display.set_caption("Box Dungeon")

box_1 = pygame.Rect(200, 200, 140, 32)

color = int(1834)

clock = pygame.time.Clock() #used for game loop

running = True
while running:
  for event in pygame.event.get():
    if event.type == pygame.QUIT:
      running = False

  screen.fill((255,255,255))

  pygame.draw.rect(screen, color, box_1)

  pygame.display.update()
  clock.tick(60) #60 fps


pygame.quit()

