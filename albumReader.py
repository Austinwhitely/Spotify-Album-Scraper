import os
import random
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


class albumReader:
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
        if fullscreen:
            options.add_argument("--start-fullscreen")

        uc.Chrome.__del__ = lambda self: None
        self.driver = uc.Chrome(options=options)

        self.driver.get(self.url)
        self.wait = WebDriverWait(self.driver, 15)

        time.sleep(4)
        self.driver.find_element(By.ID, "main-view").click()
        self.body = self.driver.find_element(By.TAG_NAME, "body")

    def scroll(self):
        self.body.send_keys(Keys.PAGE_DOWN)

    def text_reader(self):
        seen_indices = set()
        all_text = []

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
                    title = row.find_element(
                        By.CSS_SELECTOR, '[data-testid="internal-track-link"]'
                    ).text

                    artist_elements = row.find_elements(
                        By.CSS_SELECTOR, '[aria-colindex="3"] a'
                    )
                except StaleElementReferenceException:
                    break

                artists = ", ".join([a.text for a in artist_elements])

                all_text.append({"Title": title, "Artist": artists})

                if len(all_text) >= track_count:
                    break

            if len(all_text) < track_count:
                time.sleep(2)
                self.scroll()
                next_index = len(all_text) + 2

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
                    self.crash_counter += 1
                    self.scroll()

                    if self.crash_counter == 3:
                        self.driver.quit()
                        break

        self.driver.quit()
        df = pd.DataFrame(all_text, columns=["Title", "Artist"])
        df = df.replace(self.replacements, regex=True)

        print(df)
