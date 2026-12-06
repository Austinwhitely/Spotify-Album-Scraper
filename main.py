import SpotifyReader as SR
import YTMusicReader


def main():
    url = "https://open.spotify.com/playlist/54EvyvoDP1AZBgfgh5bVP1"
    sr = SR.SpotifyReader(url)
    sr.open_web(True)
    sr.text_reader()


if __name__ == "__main__":
    main()
