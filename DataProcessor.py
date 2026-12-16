import os
import csv
import pandas as pd
from pandas import _typing
import YTMReader


class DataProcessor:

    def __init__(self, homedataframe, destinationdataframe) -> None:

        self.home_df = self.clean_and_sort(dataframe=homedataframe)
        self.destination_df = self.clean_and_sort(dataframe=destinationdataframe)
        self.get_songs_to_add(homedf=self.home_df, destinationdf=self.destination_df)
        pass

    def clean_and_sort(
        self,
        dataframe=None,
        readfile=None,
        writefile=None,
    ):

        if readfile:
            df = pd.read_csv(f"temp/{readfile}.csv")
        else:
            df = dataframe

        assert df is not None
        df_manual = df[df.isna().any(axis=1)]
        df_clean = df.dropna()
        mask = ~df_clean.apply(lambda s: s.str.lower().str.strip()).duplicated()
        df_clean = df_clean[mask]

        df_manual.to_csv(
            f"temp/ManuallyAdd.csv",
            index=False,
            encoding="utf-8-sig",
        )

        def write():

            df_clean.to_csv(
                f"temp/Cleaned{writefile}.csv", index=False, encoding="utf-8-sig"
            )

        if writefile:
            write()

        self.sorter(dataframe=df_clean)
        return df_clean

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
        self.df_sorted = dataframe.sort_values(by="Title")
        self.df_sorted["Artist"] = self.df_sorted["Artist"].apply(
            lambda x: (
                ", ".join(sorted((a.strip() for a in x.split(",")), key=str.lower))
                if isinstance(x, str)
                else x
            )
        )

        if write_path:
            self.df_sorted.to_csv(
                f"temp/Sorted{write_path}.csv", index=False, encoding="utf-8-sig"
            )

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

        df_needed_songs.to_csv(
            "temp/NeededSongs.csv", index=False, encoding="utf-8-sig"
        )
        print("Completed")
        return df_needed_songs
