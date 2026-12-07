import os
import csv
import pandas as pd


class DataProcessor:

    def sorter(self, path: str):
        df = pd.read_csv(f"temp/{path}.csv")
        df = df.sort_values(by="Title")

        df.to_csv(f"temp/Sorted{path}.csv", index=False, encoding="utf-8-sig")

    def spotify_cleaner(self, path: str):
        df = pd.read_csv(f"temp/{path}.csv")

        df_manual = df[df.isna().any(axis=1)]
        df_clean = df.dropna()

        df_manual.to_csv(
            f"temp/ManuallyAdd{path}.csv", index=False, encoding="utf-8-sig"
        )
        df_clean.to_csv(f"temp/Cleaned{path}.csv", index=False, encoding="utf-8-sig")


da = DataProcessor()
da.spotify_cleaner("SavedSpotifyPlaylist")
da.sorter("CleanedSavedSpotifyPlaylist")
da.sorter("SavedYTMLikedSongs")
