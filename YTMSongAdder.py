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

    def retry_if_none(self, func, retries=3, delay=1):
        try:
            for _ in range(retries):
                value = func()
                if value:
                    return value
        except Exception as e:
            print(e)
        time.sleep(delay)
        return None

    def search(self, *, path=None, dataframe=None):
        df = pd.read_csv(rf"temp\{path}.csv")
        search_func = self.yt.search

        for row in df.itertuples():
            title = row.Title
            artist = row.Artist

            print(f"{title} {artist}")

            results = self.retry_if_none(
                lambda: search_func(
                    limit=2, query=f" {title} {artist}", ignore_spelling=False
                )
            )

            i = next(
                (
                    index
                    for index, d in enumerate(results)
                    if d.get("videoType") == "MUSIC_VIDEO_TYPE_ATV"
                ),
                8,
            )
            if i > 2:
                i = next(
                    (
                        index
                        for index, d in enumerate(results)
                        if d.get("videoType") == "MUSIC_VIDEO_TYPE_OMV"
                    ),
                    9,
                )
            if i > 2:
                i = next(
                    (
                        index
                        for index, d in enumerate(results)
                        if d.get("videoType") == "MUSIC_VIDEO_TYPE_UGC"
                    ),
                    0,
                )

            try:
                print(f"{results[i]["title"]} {results[i]["videoId"]} ")
            except Exception as e:
                try:
                    print(f"\n %%% INDEX NUMBER = {i} %%%%%")
                    print(f"\n{results[0]["title"]} !NO ID FOUND @@@@@@@@@@@@@@!")
                except Exception as e:
                    print(results)


sa = YTMSongAdder()
sa.search(path="NeededSongs")
