import pygame

pygame.init()

e_ink_size = (296 , 128)
enlarge_exponent = 4
screen_size = (e_ink_size[0]*enlarge_exponent , e_ink_size[1]*enlarge_exponent)

screen = pygame.display.set_mode(screen_size)
hardware_screen = pygame.Surface(e_ink_size)

clock = pygame.time.Clock()
font = pygame.font.Font(None, 32)


lines = [
    "PIXEL 5 5",
    "LINE 0 0 295 127",
    "RECT 10 20 60 40",
    "FRECT 90 20 40 40",
    
]
# "CIRCLE 180 40 20",
# "TRI 220 60 250 10 280 60",
# "RRECT 20 80 100 30 8",

def classify(list):
    for line in list:
        shape = line.split(" ")
        shape_name = shape[0]
        shape.pop(0)
        coords = [int(x) for x in shape[0:]]
        map(int , shape)
        match shape_name:
            case "PIXEL":
                hardware_screen.set_at(pygame.Vector2(coords[0] , coords[1]) , "black")
            case "LINE":
                pygame.draw.line(hardware_screen , "black" , (coords[0] , coords[1]) , (coords[2] , coords[3]) )
            case "RECT":
                pygame.draw.rect(hardware_screen , "black" , coords , 1)
            case "FRECT":
                pygame.draw.rect(hardware_screen , "black" , coords ,0)
            




running  = True
while running:

    # events
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        # elif event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
        #     x = 50

    # drawing
    hardware_screen.fill("white")
    # x = (x + 2) % 400
    # hardware_screen.fill("white")
    # pygame.draw.rect(hardware_screen, "black", (x, 100, 40, 40))      
    # pygame.draw.circle(hardware_screen, "black", (200, 220), 25)    
    # pygame.draw.line(hardware_screen, "black", (0, 180), (400, 180), 2)
    # hardware_screen.blit(font.render("Press space", True, "black"), (20, 20))
    classify(lines)
    enlarged_screen = pygame.transform.scale(hardware_screen ,screen_size  )#make it look bigeer with the same res
    screen.blit(enlarged_screen , (0,0))

    # pasting
    pygame.display.flip()
    clock.tick(30)




pygame.quit()