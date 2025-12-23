import os
from collections import defaultdict

def getPhotos():
    photos_dir = "static/photos"
    grouped = defaultdict(list)

    for filename in os.listdir(photos_dir):
        if filename.lower().endswith((".jpg", ".png")):
            date = filename.split("_")[1]  # YYYY-MM-DD
            grouped[date].append(filename)

    return grouped

