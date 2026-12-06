import AlbumReader as AS


def main():
    url = "https://open.spotify.com/playlist/54EvyvoDP1AZBgfgh5bVP1"
    album_reader = AS.AlbumReader(url=url)

    album_reader.open_web(True)
    album_reader.text_reader()


# AutoSS.open_web(True)

if __name__ == "__main__":
    main()
