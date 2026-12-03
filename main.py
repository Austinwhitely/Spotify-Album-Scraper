import cv2
import easyocr  # noqa: F401
import numpy as np  # noqa: F401
import pandas as pd  # noqa: F401
import pyautogui  # noqa: F401
from PIL import Image  # noqa: F401


import albumReader as AS



def main():
    url = "https://open.spotify.com/playlist/54EvyvoDP1AZBgfgh5bVP1"
    initial_offset = 350
    ALBUM_READER = AS.albumReader(initial_scroll_amount=initial_offset, url=url)

    ALBUM_READER.open_web(True)
    ALBUM_READER.text_reader()
   

# AutoSS.open_web(True)


if __name__ == "__main__":
    main()
