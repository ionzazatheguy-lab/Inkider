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

colors = [ink_color , paper_color]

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
# ai part over



def classify(line):
    global hardware_screen , show_screen , screen , screen_size , e_ink_size , flash_till

    shape = line.split(" ")
    shape_name = shape[0]
    shape.pop(0)


    try:
        coords = [int(x) for x in shape[0:]]
    except ValueError:

        return False

        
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

        case "WINDOW":
            hardware_screen.set_clip(pygame.Rect(coords[0] , coords[1] , coords[2], coords[3]))

        case "PIXEL":
            hardware_screen.set_at((coords[0] , coords[1]) , colors[coords[2]])
        case "LINE":
            pygame.draw.line(hardware_screen , colors[coords[4]] , (coords[0] , coords[1]) , (coords[2] , coords[3]) )
        case "RECT":
            pygame.draw.rect(hardware_screen , colors[coords[4]] ,( coords[0] , coords[1] , coords[2] , coords[3] ), 1)
        case "FRECT":
            pygame.draw.rect(hardware_screen , colors[coords[4]] , coords[0:4] ,0)

        case "CIRCLE":
            pygame.draw.circle(hardware_screen , colors[coords[3]],  ( coords[0] , coords[1]  ) , coords[2] , 1)

        case "FCIRCLE":
            pygame.draw.circle(hardware_screen , colors[coords[3]],  ( coords[0] , coords[1]  ) , coords[2] , 0)
            

        case "FILL":
            hardware_screen.fill(colors[coords[0]])
        

        case "TRI" | "FTRI":
            points = [(coords[0] , coords[1]) , (coords[2] , coords[3]) , (coords[4] , coords[5])]
            if shape_name == "TRI":
                pygame.draw.polygon(hardware_screen , colors[coords[6]] , points , 1)
            else:
                pygame.draw.polygon(hardware_screen , colors[coords[6]] , points , 0)

        case "RRECT" | "FRRECT":
            if shape_name == "RRECT":
                pygame.draw.rect(hardware_screen , colors[coords[5]] , coords[0:4] , 1 , border_radius = coords[4])
            else:



                pygame.draw.rect(hardware_screen , colors[coords[5]] , coords[0:4] , 0 , border_radius = coords[4])
        case "CHAR":
            # asciiii
            hardware_screen.blit(draw_char(coords[4] , coords[2] , colors[coords[3]]) , (coords[0], coords[1]))


        case "SHOW":
            show_screen = hardware_screen.copy()
            if coords[0] == 0:
                flash_till = pygame.time.get_ticks() +900 #refresh flickers
            return True
    return False




def draw_char(core , size , color):
    # like fitted like adafruit gfx
    letter = pygame.font.Font(None , 12*size).render(chr(core) , False , color)


    if letter.get_width() > 6*size:
        letter = pygame.transform.scale(letter , (6*size , letter.get_height()))
    return letter



if len(sys.argv) > 1:
    exe_path = build(sys.argv[1])
elif getattr(sys, "frozen", False):
    # packaged app: use the sketch that was compiled in advance
    exe_path = os.path.join(sys._MEIPASS, "sketch_emu.exe" if os.name == "nt" else "sketch_emu")
else:
    exe_path = build("sketch/sketch.ino")

proc = subprocess.Popen([exe_path] , stdout = subprocess.PIPE , text = True , bufsize = 1)
commands = queue.Queue()



def read_sketch():
    # works in seperate thread to prevent freezing big brain yt shi
    for line in proc.stdout:
        commands.put(line.strip())

threading.Thread(target= read_sketch , daemon= True).start()

running  = True
while running:

    # events
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        # elif event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
        #     x = 50


    while not commands.empty():
        got_show = classify(commands.get())
        if got_show:
            break
    # drawing
    
    time_left = flash_till - pygame.time.get_ticks()
    if time_left > 0:
        if (time_left // 225) % 2 == 1:
            screen.fill(ink_color)
        else:
            screen.fill(paper_color)
    else:
        enlarged_screen = pygame.transform.scale(show_screen, screen_size  )#make it look bigeer with the same res
        screen.blit(enlarged_screen , (0,0))

    # x = (x + 2) % 400
    # hardware_screen.fill("white")
    # pygame.draw.rect(hardware_screen, "black", (x, 100, 40, 40))      
    # pygame.draw.circle(hardware_screen, "black", (200, 220), 25)    
    # pygame.draw.line(hardware_screen, "black", (0, 180), (400, 180), 2)
    # hardware_screen.blit(font.render("Press space", True, "black"), (20, 20))
    # classify(lines)
    # enlarged_screen = pygame.transform.scale(hardware_screen ,screen_size  )#make it look bigeer with the same res
    # screen.blit(enlarged_screen , (0,0))

    # pasting
    pygame.display.flip()
    clock.tick(30)



proc.kill()

pygame.quit()