import os
import shutil

from ytmusicapi import YTMusic
import ytmusicapi
import pandas as pd


class YTMusicReader:

    def __init__(
        self,
        profile_dir="browser",
        temp_dir="temp",
    ):

        self.profile_path: str = os.path.abspath(profile_dir)
        self.temp_dir: str = temp_dir
        os.makedirs(self.temp_dir, exist_ok=True)
        self.yt = YTMusic(profile_dir)

    def reset_profile(self):

        if os.path.exists(self.profile_path):
            shutil.rmtree(self.profile_path)

    def save_playlist(self, name: str):
         all_playlists = self.yt.get_library_playlists(limit= 9999)
         selected_playlist= []
         
         for playlist in all_playlists:
            if playlist["name"].casefold() == name.casefold():
                 selected_playlist = YTMusic.get_playlist(playlist["playlistId"], limit= 999999)
        
   
        for track in selected_playlist["tracks"]:

            artists = ", ".join(a["name"] for a in track["artists"])
            all_songs.append({"Title": track["title"], "Artist": artists})

        df = pd.DataFrame(all_songs, columns=["Title", "Artist"]).drop_duplicates()
        df.to_csv(f"temp/{selected_playlist["title"]}.csv", index=False, encoding="utf-8-sig")
        
    def save_liked_songs(self):
        liked_songs = self.yt.get_liked_songs(limit=999999)

        all_songs = []

        for track in liked_songs["tracks"]:

            artists = ", ".join(a["name"] for a in track["artists"])
            all_songs.append({"Title": track["title"], "Artist": artists})

            df = pd.DataFrame(all_songs, columns=["Title", "Artist"]).drop_duplicates()
            df.to_csv("temp/SavedYTMLikedSongs.csv", index=False, encoding="utf-8-sig")