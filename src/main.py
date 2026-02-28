import pygame

pygame.init()

screen = pygame.display.set_mode((400, 300))
pygame.display.set_caption("Box Dungeon")

color = int(1834)

clock = pygame.time.Clock() #used for game loop

player = pygame.Rect(200, 200, 140, 32)


def draw():
 screen.fill("grey")
 pygame.draw.rect(screen, "blue", player)


running = True
while running:
  for event in pygame.event.get():
    if event.type == pygame.QUIT:
      running = False
      pygame.quit()
      exit()
 
    if event.type == pygame.KEYDOWN:
      if event.key == pygame.K_UP:
        player.y -= 5
      if event.key == pygame.K_DOWN:
        player.y += 5
      

  draw()

  pygame.display.update()
  clock.tick(60) #60 fps



