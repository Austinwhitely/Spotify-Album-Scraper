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
        x = "MUSIC_VIDEO_TYPE_ATV"
        for row in df.itertuples():
            title = row.Title
            artist = row.Artist

            print(f"{title} {artist}")

            results = self.yt.search(
                limit=0, query=f" {title} {artist}", ignore_spelling=True
            )

            i = next(
                (
                    index
                    for index, d in enumerate(results)
                    if d.get("videoType") == "MUSIC_VIDEO_TYPE_ATV"
                ),
                0,
            )
            if i > 2 | i == 0:
                i = next(
                    (
                        index
                        for index, d in enumerate(results)
                        if d.get("videoType") == "MUSIC_VIDEO_TYPE_OMV"
                    ),
                    0,
                )
            else:
                i = next(
                    (
                        index
                        for index, d in enumerate(results)
                        if d.get("videoType") == "MUSIC_VIDEO_TYPE_UGC"
                    ),
                    0,
                )
            print(f"{results[i]["title"]} {results[i]["videoId"]} ")


sa = YTMSongAdder()
sa.search(path="NeededSongs")
