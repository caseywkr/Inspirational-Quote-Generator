from datetime import datetime
import math
import os
import quote_generator
import image_getter
import font_getter
import pygame
import random
import requests
import threading
from io import BytesIO

pygame.init()

BG_COLOR = (0, 0, 0)
WIDTH, HEIGHT = (1920, 1080)
IMAGE_HEIGHT = 850
QUERIES = ["landscape", "ancient history", "wallpaper",
           "ancient roman", "scenic", "nature wallpaper"]

UI_FONT = pygame.font.Font("fonts/CastoroTitling-Regular.ttf", 36)
LOADING_FONT = pygame.font.Font("fonts/CastoroTitling-Regular.ttf", 55)
DATE_FONT = pygame.font.SysFont("Georgia", 24)

SAVE_DIR = os.path.expanduser("~/Library/Application Support/InspirationalQuotes/")
SAVE_FILE_DIR = os.path.expanduser("~/Library/Application Support/InspirationalQuotes/quote_history.txt")

dark_amount = 0
left_arrow_alpha = 0
right_arrow_alpha = 0
clock = pygame.time.Clock()

screen = pygame.display.set_mode((WIDTH, HEIGHT), flags=pygame.SCALED, vsync=1)
pygame.display.set_caption("Inspirational Quote Generator (2.0)")

right_arrow = pygame.transform.scale(pygame.image.load("textures/arrow.png"), (70, 70))
left_arrow = pygame.transform.flip(right_arrow, True, False)
right_arrow.set_alpha(50)
left_arrow.set_alpha(50)

app_icon = pygame.image.load("textures/app_icon.png")
pygame.display.set_icon(app_icon)

bg_img_url_to_load = None

bg_img = None
quote_font = None
attribution_font = None
quote = None
quote_pos = None
quote_color = None

bg_img_old = None
quote_font_old = None
attribution_font_old = None
quote_old = None
quote_pos_old = None
quote_color_old = None

current_avg_color = None
lerped_avg_color = (0, 0, 0)

current_offset = 0
image_x_offset = 0
old_image_x_offset = 0

current_time_display = ""

left_arrow_pos = (50, HEIGHT - 75)
right_arrow_pos = (WIDTH - 50, HEIGHT - 75)

generating = False
generation_message = ""

count = 0
try:
    with open(SAVE_FILE_DIR, 'r') as q:
        count = len(q.readlines())
except FileNotFoundError:
    if not os.path.exists(SAVE_DIR):
        os.makedirs(SAVE_DIR)
    f = open(SAVE_FILE_DIR, "a")
    f.close()


def blit_text_with_shadow(rendered_text, original_text, font, rect, color, avg):
    shadow_color = (color[0] / 2, color[1] / 2, color[2] / 2) if (color[0] + color[1] + color[2]) / 3 > 100 else avg
    shaded_text = font.render(original_text, True, shadow_color)
    shadow_rect = pygame.Rect(rect.x + 2, rect.y + 2, rect.width, rect.height)
    screen.blit(shaded_text, shadow_rect)
    screen.blit(rendered_text, rect)


def set_image_async(url):
    global bg_img, bg_img_url_to_load

    bg_img_url_to_load = requests.get(url)


def set_image(url):
    global bg_img

    response = requests.get(url)
    bg_img = pygame.image.load(BytesIO(response.content))
    scale = IMAGE_HEIGHT / bg_img.get_height()
    bg_img = pygame.transform.scale(bg_img, (bg_img.get_width() * scale, bg_img.get_height() * scale))


def get_average_brightness(surf):
    color = pygame.transform.average_color(surf, surf.get_rect())
    pixel_count = pygame.mask.from_surface(surf).count()
    scale = surf.get_width() * surf.get_height() / pixel_count
    return (round(color[0] * scale) + round(color[1] * scale) + round(color[2] * scale)) / (3 * 255)


def get_average_color(surf):
    color = pygame.transform.average_color(surf, surf.get_rect())
    pixel_count = pygame.mask.from_surface(surf).count()
    scale = surf.get_width() * surf.get_height() / pixel_count
    return round(color[0] * scale), round(color[1] * scale), round(color[2] * scale)


def smooth_lerp(start, dest, progress):
    return start * (1 - progress) + (dest * progress)


def randomize():
    global quote, quote_pos, quote_color, quote_font, attribution_font, count, image_x_offset, generating, \
        bg_img_old, quote_old, quote_pos_old, quote_color_old, quote_font_old, attribution_font_old, \
        old_image_x_offset, current_avg_color, current_time_display, generation_message

    old_image_x_offset = image_x_offset
    image_x_offset = 9999

    generation_message = None

    bg_img_old = bg_img
    quote_old = quote
    quote_pos_old = quote_pos
    quote_color_old = quote_color
    quote_font_old = quote_font
    attribution_font_old = attribution_font

    generating = True

    font_url = font_getter.download_random_font()

    chosen_query = random.choice(QUERIES)
    img_url = image_getter.get_random_image(chosen_query, IMAGE_HEIGHT, WIDTH, random.random() > 0.9)

    bg_width = img_url[1][0]
    bg_height = img_url[1][1]
    k = IMAGE_HEIGHT / bg_height
    bg_width *= k
    bg_height *= k

    set_image_async(img_url[0])

    word_amount = random.randint(1, 4)
    if random.random() < 0.06:
        word_amount = 5
    quote = quote_generator.generate_sentence(word_amount)
    print(word_amount)

    quote_pos = (random.randint(int(WIDTH / 2 - bg_width / 2 + 30),
                                int(WIDTH / 2 + bg_width / 2 - 30)),
                 (random.randint(int(HEIGHT / 2 - bg_height / 2 + 70),
                                 int(HEIGHT / 2 + bg_height / 2 - 100))))

    good_size = False
    font_name = ""
    big_size = 0
    iterations = 0
    while not good_size:
        iterations += 1

        if iterations < 10:
            big_size = random.randint(52, 70)
        elif iterations < 30:
            big_size = random.randint(30, 52)
        elif iterations < 60:
            big_size = random.randint(15, 30)
        else:
            big_size = random.randint(5, 15)

        small_size = int(big_size / 2)
        font_dir = font_getter.get_current_font_dir()
        font_name = os.listdir("current_font")[0]

        quote_font = pygame.font.Font(font_dir, big_size)
        attribution_font = pygame.font.Font(font_dir, small_size)
        quote_too_big = quote_font.render(quote[0], True, (0, 0, 0)).get_width() > bg_width
        attribution_too_big = attribution_font.render(quote[1], True, (0, 0, 0)).get_width() > bg_width

        print("Fonts picked")

        if not quote_too_big and not attribution_too_big:
            good_size = True
        else:
            print("Text too big; rejected")

    current_time = datetime.now().strftime("%b %d, %Y at %H:%M")
    current_time_display = current_time

    history = open(SAVE_FILE_DIR, 'a')
    history.write(f"{quote[0]}|{quote[1]}|{img_url[0]}|{font_url}|{font_name}|{big_size}|{quote_pos[0]}|{quote_pos[1]}|{chosen_query}|{bg_width}|{current_time}|\n")
    history.close()

    count += 1

    generating = False
    image_x_offset = WIDTH

    current_avg_color = None


def load_quote(offset, left):
    global quote, quote_pos, quote_color, quote_font, attribution_font, quote_old, quote_pos_old, \
        quote_color_old, quote_font_old, attribution_font_old, bg_img_old, image_x_offset, old_image_x_offset, \
        current_avg_color, current_time_display

    old_image_x_offset = image_x_offset
    image_x_offset = -9999 if left else 9999

    bg_img_old = bg_img
    quote_old = quote
    quote_pos_old = quote_pos
    quote_color_old = quote_color
    quote_font_old = quote_font
    attribution_font_old = attribution_font

    history = open(SAVE_FILE_DIR, "r")

    lines = history.readlines()
    this_quote_n = len(lines) - 1
    data = lines[this_quote_n - offset].split("|")

    quote = [data[0], data[1]]
    set_image_async(data[2])
    font_getter.download_specific_font(data[3], data[4])
    font_dir = font_getter.get_current_font_dir()

    quote_font = pygame.font.Font(font_dir, int(data[5]))
    attribution_font = pygame.font.Font(font_dir, int(int(data[5]) / 2))

    quote_pos = (int(data[6]), int(data[7]))
    history.close()

    img_width = bg_img_old.get_width()
    left_side_pos = -img_width - ((WIDTH - img_width) / 2) - 300
    image_x_offset = left_side_pos if left else WIDTH + 300

    current_time_display = data[10]

    current_avg_color = None


randomize()

t = 0
running = True
while running:
    t += 1

    mouse_pos = pygame.mouse.get_pos()

    overlaps_left_arrow = pygame.Rect(left_arrow_pos[0], left_arrow_pos[1], 70, 70).collidepoint(mouse_pos)
    overlaps_right_arrow = pygame.Rect(right_arrow_pos[0], right_arrow_pos[1], 70, 70).collidepoint(mouse_pos)

    if overlaps_left_arrow:
        left_arrow_alpha = smooth_lerp(left_arrow_alpha, 255, 0.3)
        left_arrow_pos = (smooth_lerp(left_arrow_pos[0], 50 + math.sin(t/22) * 15, 0.05),
                          smooth_lerp(left_arrow_pos[1], HEIGHT - 75, 0.05))
    else:
        left_arrow_alpha = smooth_lerp(left_arrow_alpha, 50, 0.3)
        left_arrow_pos = (smooth_lerp(left_arrow_pos[0], 50, 0.05), smooth_lerp(left_arrow_pos[1], HEIGHT - 75, 0.05))

    if overlaps_right_arrow:
        right_arrow_alpha = smooth_lerp(right_arrow_alpha, 255, 0.3)
        right_arrow_pos = (smooth_lerp(right_arrow_pos[0],
                                       WIDTH - 50 - right_arrow.get_width() + math.sin(t/22) * 15, 0.05),
                           smooth_lerp(right_arrow_pos[1], HEIGHT - 75, 0.05))
    else:
        right_arrow_alpha = smooth_lerp(right_arrow_alpha, 50, 0.3)
        right_arrow_pos = (smooth_lerp(right_arrow_pos[0], WIDTH - 50 - right_arrow.get_width(), 0.05),
                           smooth_lerp(right_arrow_pos[1], HEIGHT - 75, 0.05))

    for event in pygame.event.get():
        if generating:
            break

        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_RIGHT and abs(image_x_offset) != 9999 and current_offset != 0:
                current_offset = 0
                threading.Thread(target=load_quote, args=(current_offset, False)).start()
            if event.key == pygame.K_LEFT and abs(image_x_offset) != 9999 and current_offset < count - 1:
                current_offset = count - 1
                threading.Thread(target=load_quote, args=(current_offset, True)).start()
        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1 and overlaps_right_arrow:
                if current_offset == 0:
                    if dark_amount == 0:
                        threading.Thread(target=randomize).start()
                else:
                    if abs(image_x_offset) != 9999:
                        current_offset -= 1
                        threading.Thread(target=load_quote, args=(current_offset, False)).start()
            if event.button == 1 and current_offset < count - 1 and overlaps_left_arrow and abs(image_x_offset) != 9999:
                current_offset += 1
                threading.Thread(target=load_quote, args=(current_offset, True)).start()

    if bg_img_url_to_load is not None:
        bg_img = pygame.image.load(BytesIO(bg_img_url_to_load.content))
        scale = IMAGE_HEIGHT / bg_img.get_height()
        bg_img = pygame.transform.scale(bg_img, (bg_img.get_width() * scale, bg_img.get_height() * scale))
        quote_color = (255, 255, 255) if get_average_brightness(bg_img) < 0.6 else (0, 0, 0)
        bg_img_url_to_load = None

    if current_avg_color is None:
        current_avg_color = get_average_color(bg_img)

    lerped_avg_color = (smooth_lerp(lerped_avg_color[0], current_avg_color[0] / 4, 0.05),
                        smooth_lerp(lerped_avg_color[1], current_avg_color[1] / 4, 0.05),
                        smooth_lerp(lerped_avg_color[2], current_avg_color[2] / 4, 0.05))

    highlight = (min(255, 10 + lerped_avg_color[0] * 2), min(255, 10 + lerped_avg_color[1] * 2), min(255, 10 + lerped_avg_color[2] * 2))

    screen.fill(lerped_avg_color)

    if generating:
        if generation_message is None:
            first_word = random.choice(['GENERATING', 'PREPARING', 'COMING UP WITH'])
            second_word = random.choice(['DEEPLY', 'VERY', 'SUPER', 'SUPREMELY'])
            third_word = random.choice(['PROFOUND', 'IMPACTFUL', 'MEANINGFUL', 'WISE', 'INSPIRATIONAL', 'MOTIVATIONAL',
                                        'INTELLECTUAL', 'PHILOSOPHICAL', 'POWERFUL', 'THOUGHT-PROVOKING'])
            generation_message = f"{first_word} A {second_word} {third_word} QUOTE"
        loading = LOADING_FONT.render(f"{generation_message}{'.' * (int(t / 35) % 4)}", True, highlight)
        screen.blit(loading, (WIDTH / 2 - loading.get_width() / 2, HEIGHT / 2 - loading.get_height() / 2))

    screen.blit(bg_img, ((WIDTH - bg_img.get_width()) / 2 + image_x_offset,
                         (HEIGHT - bg_img.get_height()) / 2))

    quote_text = quote_font.render(quote[0], True, quote_color)
    attribution_text = attribution_font.render(quote[1], True, quote_color)

    quote_rect = quote_text.get_rect()
    quote_rect.bottomleft = (quote_pos[0] + image_x_offset, quote_pos[1])
    attribution_rect = attribution_text.get_rect()
    attribution_rect.topleft = (quote_pos[0] + image_x_offset, quote_pos[1])

    img_width_max = WIDTH / 2 + bg_img.get_width() / 2
    img_height_max = HEIGHT / 2 + bg_img.get_height() / 2

    if quote_pos[0] + quote_text.get_width() > img_width_max \
            or quote_pos[0] + attribution_text.get_width() > img_width_max:
        quote_rect = quote_text.get_rect()
        quote_rect.bottomright = (img_width_max - 10 + image_x_offset, quote_pos[1])
        attribution_rect = attribution_text.get_rect()
        attribution_rect.topright = (img_width_max - 10 + image_x_offset, quote_pos[1])

    blit_text_with_shadow(quote_text, quote[0], quote_font, quote_rect, quote_color, current_avg_color)
    blit_text_with_shadow(attribution_text, quote[1], attribution_font, attribution_rect, quote_color, current_avg_color)

    if bg_img_old is not None:
        screen.blit(bg_img_old, ((WIDTH - bg_img.get_width()) / 2 + old_image_x_offset,
                             (HEIGHT - bg_img.get_height()) / 2))

        quote_text_old = quote_font_old.render(quote_old[0], True, quote_color_old)
        attribution_text_old = attribution_font_old.render(quote_old[1], True, quote_color_old)

        quote_rect_old = quote_text_old.get_rect()
        quote_rect_old.bottomleft = (quote_pos_old[0] + old_image_x_offset, quote_pos_old[1])
        attribution_rect_old = attribution_text_old.get_rect()
        attribution_rect_old.topleft = (quote_pos_old[0] + old_image_x_offset, quote_pos_old[1])

        img_width_max_old = WIDTH / 2 + bg_img_old.get_width() / 2
        img_height_max_old = HEIGHT / 2 + bg_img_old.get_height() / 2

        if quote_pos_old[0] + quote_text_old.get_width() > img_width_max_old \
                or quote_pos_old[0] + attribution_text_old.get_width() > img_width_max_old:
            quote_rect_old = quote_text_old.get_rect()
            quote_rect_old.bottomright = (img_width_max_old - 10 + old_image_x_offset, quote_pos_old[1])
            attribution_rect_old = attribution_text_old.get_rect()
            attribution_rect_old.topright = (img_width_max_old - 10 + old_image_x_offset, quote_pos_old[1])

        screen.blit(quote_text_old, quote_rect_old)
        screen.blit(attribution_text_old, attribution_rect_old)

    if generating:
        w = bg_img_old.get_width()
        left_side = -w - ((WIDTH - w) / 2) - 300
        old_image_x_offset = smooth_lerp(old_image_x_offset, left_side, 0.05)
    else:
        if image_x_offset < 0:
            if image_x_offset != -9999:
                image_x_offset = smooth_lerp(image_x_offset, 0, 0.05)
            old_image_x_offset = smooth_lerp(old_image_x_offset, WIDTH + 300, 0.05)
        if image_x_offset > 0:
            if image_x_offset != 9999:
                image_x_offset = smooth_lerp(image_x_offset, 0, 0.05)
            if bg_img_old is not None:
                w = bg_img_old.get_width()
                left_side = -w - ((WIDTH - w) / 2) - 300
                old_image_x_offset = smooth_lerp(old_image_x_offset, left_side, 0.05)

    left_arrow.set_alpha(left_arrow_alpha)
    right_arrow.set_alpha(right_arrow_alpha)

    pygame.draw.rect(screen, (lerped_avg_color[0] / 2, lerped_avg_color[1] / 2, lerped_avg_color[2] / 2), (0, HEIGHT - 80, WIDTH, 80))
    pygame.draw.rect(screen, (lerped_avg_color[0] / 2, lerped_avg_color[1] / 2, lerped_avg_color[2] / 2), (0, 0, WIDTH, 80))

    screen.blit(right_arrow, right_arrow_pos)
    screen.blit(left_arrow, left_arrow_pos)

    title = UI_FONT.render(f"Quote #{count - current_offset}", True, highlight)
    screen.blit(title, (WIDTH / 2 - title.get_width() / 2, 22))

    date = DATE_FONT.render(current_time_display, True, highlight)
    screen.blit(date, (WIDTH / 2 - date.get_width() / 2, HEIGHT - 27 - date.get_height()))

    pygame.display.flip()
    clock.tick(60)

