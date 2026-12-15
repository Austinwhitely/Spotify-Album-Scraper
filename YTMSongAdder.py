import os
import shutil
import time
from ytmusicapi import YTMusic
import ytmusicapi
import pandas as pd
import re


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

    def strip_brackets(self, s: str) -> str:
        s = re.sub(r"\([^)]*\)|\[[^\]]*\]", "", s)
        s = re.split(r"\s+-\s+", s, maxsplit=1)[0]
        return re.sub(r"\s+", " ", s).strip()

    def search(self, *, path=None, dataframe=None):
        df = pd.read_csv(rf"temp\{path}.csv")
        search_func = self.yt.search

        spell_help_match_count = 0
        no_help_match_count = 0

        for row in df.itertuples():
            title = row.Title
            artist = row.Artist
            print(f"{title} {artist}")

            results = self.retry_if_none(
                lambda: search_func(
                    limit=2, query=f" {title} {artist}", ignore_spelling=True
                )
            )
            try:
                i = next(
                    (
                        index
                        for index, d in enumerate(results)
                        if d.get("videoType") == "MUSIC_VIDEO_TYPE_ATV"
                    ),
                    8,
                )
            except Exception as e:
                print(results)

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
            title = self.strip_brackets(title)
            match = bool(
                re.search(
                    re.escape(title),
                    results[i]["title"],
                    re.IGNORECASE,
                )
            )
            try:
                # print(f"{results[i]["title"]} {results[i]["videoId"]} ")
                if match:
                    no_help_match_count += 1
                    # print("### TITLE MATCHES ###\n")
                else:
                    continue
                    # print("@@@ TITLE DOES NOT MATCH @@@\n")
            except Exception as e:
                print(f"\n %%% INDEX NUMBER = {i} %%%%%")
                print(f"\n{results[0]["title"]} !NO ID FOUND @@@@@@@@@@@@@@!")

        print(f"NO AUTOCORRECT MATCHES: {no_help_match_count}")


sa = YTMSongAdder()
sa.search(path="NeededSongs")
