import requests
import random
import os

key = "AIzaSyCc8Va7BoomW07k_dTFdewGo0HnVWxJ55Y"
fonts = requests.get(f"https://www.googleapis.com/webfonts/v1/webfonts?key={key}").json()
disallowed_fonts = ["flow", "content", "noto", "material symbols rounded", "wavefont", "nabla", "khmer", "barcode",
                    "asset", "icons"]


def download_random_font():
    if len(os.listdir('current_font')) > 0:
        current_font_file = os.listdir('current_font')[0]
        os.remove(f"current_font/{current_font_file}")

    while True:
        try:
            font = random.choice(fonts.get("items"))
            regular_font = font.get("files").get("regular")
            ttf = requests.get(regular_font, allow_redirects=True)
            name = font.get("family")
            bad = False
            for disallowed in disallowed_fonts:
                if disallowed in name.lower():
                    print(f"Disallowed font picked; retrying ({name})")
                    bad = True
            if bad:
                continue
            open(f"current_font/{name}.ttf", 'wb').write(ttf.content)
            return regular_font
        except requests.exceptions.MissingSchema:
            continue


def download_specific_font(url, name):
    if len(os.listdir('current_font')) > 0:
        current_font_file = os.listdir('current_font')[0]
        os.remove(f"current_font/{current_font_file}")

    ttf = requests.get(url, allow_redirects=True)
    open(f"current_font/{name}", 'wb').write(ttf.content)


def get_current_font_dir():
    if len(os.listdir('current_font')) > 0:
        return f"current_font/{os.listdir('current_font')[0]}"
    return None
