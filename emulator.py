import pygame
import subprocess
import threading
import queue
import sys
import os


pygame.init()

e_ink_size = (296 , 128)
enlarge_exponent = 4
screen_size = (e_ink_size[0]*enlarge_exponent , e_ink_size[1]*enlarge_exponent)

screen = pygame.display.set_mode(screen_size)
pygame.display.set_caption("E-ink emulator")

hardware_screen = pygame.Surface(e_ink_size)
show_screen = pygame.Surface(e_ink_size)

clock = pygame.time.Clock()
font = pygame.font.Font(None, 32)


# lines = [
#     "PIXEL 5 5",
#     "LINE 0 0 295 127",
#     "RECT 10 20 60 40",
#     "FRECT 90 20 40 40",
    
# ]
# # "CIRCLE 180 40 20",
# # "TRI 220 60 250 10 280 60",
# # "RRECT 20 80 100 30 8",

paper_color = (222 , 222 , 214)
ink_color = (30,30,30)

colors = [paper_color , ink_color]

flash_till = 0

hardware_screen.fill(paper_color)
show_screen.fill(paper_color)

# ai part
def build(sketch_path):
    # compile the .ino as c++ so the emulator can run it
    exe_path = os.path.abspath("sketch_emu.exe" if os.name == "nt" else "sketch_emu")
    sketch_folder = os.path.dirname(os.path.abspath(sketch_path))
    result = subprocess.run(["g++" , "-std=c++17" , "-I" , sketch_folder , "-x" , "c++" , sketch_path , "-o" , exe_path , "-pthread"])
    if result.returncode != 0:
        sys.exit("compile failed , errors are above")
    return exe_path




def classify(list):
    global hardware_screen , show_screen , screen_size , e_ink_size , flash_till
    for line in list:
        shape = line.split(" ")
        shape_name = shape[0]
        shape.pop(0)


        try:
            coords = [int(x) for x in shape[0:]]
        except ValueError:

            return false

        
        match shape_name:
            case "SIZE":
                # change in rotation so screen size change also
                if (coords[0] , coords[1]) != e_ink_size:
                    e_ink_size = (coords[0] , coords[1])
                    screen_size = (e_ink_size[0] * enlarge_exponent , e_ink_size[1]*enlarge_exponent)
                    screen = pygame.display.set_mode(screen_size)
                    hardware_screen = pygame.Surface(e_ink_size)
                    hardware_screen.fill(paper_color)
                    show_screen = hardware_screen.copy()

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