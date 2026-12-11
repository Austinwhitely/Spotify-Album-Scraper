import os
import shutil
import time
from ytmusicapi import YTMusic
import ytmusicapi
import pandas as pd


class YTMSongAdder:

    def __init__(
        self,
        profile_dir="browser.json",
        temp_dir="temp",
    ):
        self.profile_path: str = os.path.abspath(profile_dir)
        self.temp_dir: str = temp_dir
        os.makedirs(self.temp_dir, exist_ok=True)
        self.yt = YTMusic(profile_dir)

    def search(self, *, path=None, dataframe=None):
        df = pd.read_csv(f"temp\{path}.csv")

        for row in df.itertuples():
            title = row.Title
            artist = row.Artist

            print(f"{title} {artist}")

            results = self.yt.search(query=f"{title} {artist}", ignore_spelling=True)
            print(f"{results[0]["title"]} {results[0]["videoId"]} ")


sa = YTMSongAdder()
sa.search(path="NeededSongs")
