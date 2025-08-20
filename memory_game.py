import pygame
import random
import time 
import requests
from io import BytesIO
from PIL import Image

pygame.init()

screen_width=700
screen_height=700
card_size=175
grid_size=4
white=(255,255,255)
flip_delay=0.5
button_width=140
black=(0,0,0)
button_height=40
timer_limit=60

image_urls = [
    "https://media.geeksforgeeks.org/wp-content/uploads/20240311120810/f.webp",
    "https://media.geeksforgeeks.org/wp-content/uploads/20240311121011/d.webp",
    "https://media.geeksforgeeks.org/wp-content/uploads/20240311120802/a.webp",
    "https://media.geeksforgeeks.org/wp-content/uploads/20240311120802/b.webp",
    "https://media.geeksforgeeks.org/wp-content/uploads/20240311120801/c.webp",
    "https://media.geeksforgeeks.org/wp-content/uploads/20240311122347/z.webp",
    "https://media.geeksforgeeks.org/wp-content/uploads/20240311122913/y.webp",
    "https://media.geeksforgeeks.org/wp-content/uploads/20240311122913/x.webp"
]

screen=pygame.display.set_mode((screen_width,screen_height))
pygame.display.set_caption("Memory Puzzle Game")

# using requests to download images from above urls convert to png and use as pygame image
response=requests.get("https://media.geeksforgeeks.org/wp-content/uploads/20240311145552/geeksforgeeks.png")
image=Image.open(BytesIO(response.content))
image=image.convert("RGB")
with BytesIO() as img_bytes:
    image.save(img_bytes,"PNG")
    img_bytes.seek(0)
    card_back=pygame.image.load(img_bytes)
card_images=[]
for url in image_urls:
    response=requests.get(url)
    image=Image.open(BytesIO(response.content))
    image=image.convert("RGB")
    with BytesIO() as img_bytes:
        image.save(img_bytes,"PNG")
        img_bytes.seek(0)
        card_images.append(pygame.image.load(img_bytes))

card_images *=2
random.shuffle(card_images)
card_state=[False]*(grid_size**2)
flipped_cards=[]
matched_pairs=0
timer_start_time=time.time()
font=pygame.font.Font(None,36)
moves=0
def point_in_rect(point,rect):
    x,y=point
    rx,ry,rw,rh=rect
    return rx<x<rx+rw and ry<y<ry+rh
def draw_restart_button():
    restart_button_rect=(screen_width-button_width-20,20,button_width,button_height)
    pygame.draw.rect(screen,white,restart_button_rect)
    restart_text=font.render("Restart Game", True ,(0,0,0))
    text_rect=restart_text.get_rect(center=(restart_button_rect[0] +button_width/2,restart_button_rect[1] + button_height/2))
    screen.blit(restart_text,text_rect)
def draw_timer():
    elapsed_time=max(0,int(time.time()-timer_start_time))
    remaining_time=max(0,timer_limit-elapsed_time)
    timer_text=font.render(f"Time: {remaining_time}s",True,black)
    screen.blit(timer_text,(screen_width-150,10))
def display_message(message):
    message_text=font.render(message,True,black)
    text_rect=message_text.get_rect(center=(screen_width//2,screen_height//2))
    screen.blit(message_text,text_rect)

running=True
while running:
    for event in pygame.event.get():
        if event.type==pygame.QUIT:
            running=False
        elif event.type==pygame.MOUSEBUTTONDOWN:
            mouse_x,mouse_y=pygame.mouse.get_pos()
            restart_button_rect=(screen_width-button_width-20,20,button_width,button_height)
            if point_in_rect((mouse_x,mouse_y),restart_button_rect):
                random.shuffle(card_images)
                card_state=[False]*(grid_size**2)
                flipped_cards=[]
                matched_pairs=0
                moves=0
                timer_start_time=time.time()
            else:
                col=mouse_x //card_size
                row=mouse_y //card_size
                index=row * grid_size + col
                if not card_state[index] and len(flipped_cards)<2:
                    card_state[index] =True
                    flipped_cards.append(index)
                    moves+=1
    screen.fill(white)

    for i in range(grid_size):
        for j in range(grid_size):
            index=i*grid_size +j
            pygame.draw.rect(screen,white,(j*card_size,i*card_size,card_size,card_size))
            if card_state[index] or index in flipped_cards:
                card=card_images[index]
            else:
                card=card_back
            card=pygame.transform.scale(card,(card_size-8,card_size-8))
            screen.blit(card,(j*card_size+4,i*card_size+4))
    moves_text=font.render(f"Moves: {moves}",True,white)
    screen.blit(moves_text,(10,10))
    draw_restart_button()
    draw_timer()

    if len(flipped_cards)==2:
        time.sleep(flip_delay)
        if card_images[flipped_cards[0]] ==card_images[flipped_cards[1]]:
            matched_pairs+=1
            flipped_cards=[]
        else:
            card_state[flipped_cards[0]]=False
            card_state[flipped_cards[1]]=False
            flipped_cards=[]
    if matched_pairs==grid_size**2 //2:
        display_message("Congratulation! You found all the pairs!")
        pygame.display.flip()
        time.sleep(2)
        running=False
    elapsed_time=time.time()-timer_start_time
    if elapsed_time>=timer_limit:
        display_message("Time's up! You lost the game.")
        pygame.display.flip()
        time.sleep(10)
        running=False
    pygame.display.flip()
pygame.quit()


