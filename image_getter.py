import pixabay.core
import random

px = pixabay.core("41553230-f2005952fd3833e7bb4e6f928")


def get_random_image(query, image_height, screen_width, grayscale):
    while True:
        try:
            query_result = px.query(
                query=query,
                category="all",
                safeSearch=True,
                image_type="photo",
                orientation="horizontal",
                colors=("grayscale" if grayscale else "all")
            )
            chosen = random.choice(query_result)
            w = chosen.getImageWidth()
            h = chosen.getImageHeight()
            url = chosen.getLargeImageURL()
            scale = image_height / h
            if w * scale > screen_width:
                print(f"Too large to display; image {url} rejected")
                continue
            return [url, (w, h)]
        except (IndexError, TypeError) as error:
            print(f"{error}--{str(query)}")
            continue
