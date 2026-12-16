import os
import csv
import pandas as pd
from pandas import _typing


class DataProcessor:

    def cleaner(self, *, dataframe=None, readFile=None, writeFile=None):

        if readFile:
            df = pd.read_csv(f"temp/{readFile}.csv")
        else:
            df = dataframe

        assert df is not None
        df_manual = df[df.isna().any(axis=1)]
        df_clean = df.dropna()
        mask = ~df_clean.apply(lambda s: s.str.lower().str.strip()).duplicated()
        df_clean = df_clean[mask]

        def write():
            df_manual.to_csv(
                f"temp/ManuallyAdd{writeFile}.csv",
                index=False,
                encoding="utf-8-sig",
            )
            df_clean.to_csv(
                f"temp/Cleaned{writeFile}.csv", index=False, encoding="utf-8-sig"
            )

        if writeFile:
            write()

        return df_manual, df_clean

    def sorter(
        self,
        *,
        dataframe=None,
        write_path=None,
        read_path=None,
    ):

        if read_path:
            dataframe = pd.read_csv(f"temp/{read_path}.csv")

        assert dataframe is not None
        df_sorted = dataframe.sort_values(by="Title")
        df_sorted["Artist"] = df_sorted["Artist"].apply(
            lambda x: (
                ", ".join(sorted((a.strip() for a in x.split(",")), key=str.lower))
                if isinstance(x, str)
                else x
            )
        )

        if write_path:
            df_sorted.to_csv(
                f"temp/Sorted{write_path}.csv", index=False, encoding="utf-8-sig"
            )

        return df_sorted

    def get_songs_to_add(self, homedf: pd.DataFrame, destinationdf: pd.DataFrame):

        df = homedf
        df_temp = df.merge(
            destinationdf[["Title", "Artist"]].drop_duplicates(),
            on=None,
            how="left",
            indicator=True,
        )

        df_needed_songs = df_temp[df_temp["_merge"] == "left_only"].drop(
            columns="_merge"
        )

        print(df_needed_songs)
        return df_needed_songs


dp = DataProcessor()
df_sorted_spotify = dp.sorter(write_path="Spotify", read_path="SavedSpotifyPlaylist")
df_sorted_ytm = dp.sorter(write_path="YTM", read_path="SavedYTMLikedSongs")

df_spotify_manually_add, df_clean_spotify = dp.cleaner(dataframe=df_sorted_spotify)
df_ytm_manually_add, df_clean_ytm = dp.cleaner(dataframe=df_sorted_ytm, writeFile="YTM")


needed_songs = dp.get_songs_to_add(df_clean_spotify, df_clean_ytm)
needed_songs.to_csv("temp/NeededSongs.csv", index=False, encoding="utf-8-sig")


needed_songs = needed_songs.loc[0].iat[0]
print(needed_songs)
