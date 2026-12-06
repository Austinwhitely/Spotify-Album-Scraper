import os
import shutil
import time

import undetected_chromedriver as uc
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.common.exceptions import (
    NoSuchElementException,
    TimeoutException,
    StaleElementReferenceException,
)

import pandas as pd
from selenium.webdriver.support import expected_conditions as ec
from selenium.webdriver.support.ui import WebDriverWait


class AlbumReader:
    """Read album track titles and artists from a Spotify web page."""

    def __init__(
        self,
        url,
        profile_dir="chrome_profile",
        temp_dir="temp",
    ):

        self.counter: int = 0
        self.replacements: dict = {
            "_": " ",
            ";": ",",
            ":": ",",
            r"\b[Ff]eat[.]?": "",
            r"\b[Ff]t[.]?": "",
        }

        self.url: str = url
        self.profile_path: str = os.path.abspath(profile_dir)
        self.temp_dir: str = temp_dir
        self.crash_counter: int = 0

        os.makedirs(self.temp_dir, exist_ok=True)

    def reset_profile(self):

        if os.path.exists(self.profile_path):
            shutil.rmtree(self.profile_path)
        self.open_web(False)
        input("Log in, then press any key to continue")

    def open_web(self, fullscreen: bool):
        profile_path = os.path.abspath("chrome_profile")

        options = uc.ChromeOptions()
        options.add_argument(f"--user-data-dir={profile_path}")
        options.add_argument("--force-device-scale-factor=0.7")
        if fullscreen:
            options.add_argument("--start-fullscreen")

        uc.Chrome.__del__ = lambda self: None
        self.driver = uc.Chrome(options=options)

        self.driver.get(self.url)
        self.wait = WebDriverWait(self.driver, 5)

        time.sleep(4)
        self.driver.find_element(By.ID, "main-view").click()
        self.body = self.driver.find_element(By.TAG_NAME, "body")

    def scroll(self):
        self.body.send_keys(Keys.PAGE_DOWN)

    def text_reader(self):
        all_text = []
        seen = set()
        track_count_element = self.driver.find_elements(
            By.CSS_SELECTOR, "[aria-rowcount]"
        )
        track_count = track_count_element[1].get_attribute("aria-rowcount")
        track_count = int(track_count or 1) - 1
        print(track_count)

        while len(all_text) < track_count:

            track_rows = self.driver.find_elements(
                By.CSS_SELECTOR,
                'div[role="row"][aria-rowindex]:has([data-testid="tracklist-row"])',
            )

            for row in track_rows:

                try:

                    row_index = row.get_attribute("aria-rowindex")

                    if row_index in seen:
                        continue

                    title = row.find_element(
                        By.CSS_SELECTOR, '[data-testid="internal-track-link"]'
                    ).text

                    artist_elements = row.find_elements(
                        By.CSS_SELECTOR, '[aria-colindex="3"] a'
                    )
                    artists = ", ".join([a.text for a in artist_elements])
                    all_text.append({"Title": title, "Artist": artists})

                    seen.add(row_index)

                except StaleElementReferenceException:
                    continue

            if len(all_text) >= track_count - 1:
                break

            next_index = len(all_text) + 2
            self.scroll()
            try:

                self.wait.until(
                    ec.presence_of_element_located(
                        (
                            By.CSS_SELECTOR,
                            f'div[role="row"][aria-rowindex="{next_index}"]',
                        )
                    )
                )

            except TimeoutException:
                continue

        self.driver.quit()

        df = pd.DataFrame(all_text, columns=["Title", "Artist"]).drop_duplicates()

        df = df.replace(self.replacements, regex=True)
        df.to_csv("temp/SavedPlaylist.csv", index=False, encoding="utf-8-sig")
        print("successfully completed")
