import os
import shutil

from ytmusicapi import YTMusic
import ytmusicapi
import pandas as pd


class YTMSongAdder:

    def __init__(
        self,
        profile_dir="browser.json",
        temp_dir="temp",
    ):
    
    