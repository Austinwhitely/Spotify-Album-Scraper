import os
import random
import shutil
import time

import undetected_chromedriver as uc
from PIL import Image, ImageGrab
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.common.exceptions import NoSuchElementException
import pandas as pd


class albumReader:
    def __init__(
        self,
        initial_scroll_amount: int,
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
        self.inital_scroll_amnt: int = initial_scroll_amount
        self.profile_path: str = os.path.abspath(profile_dir)
        self.temp_dir: str = temp_dir
        self.counter: int = 0
        self.driver = uc.Chrome()
        self.init_scroll_script: str = """
        const scrollAmount = arguments[0];
        const elements = document.querySelectorAll('*');
        for (let el of elements) {
            if (el.scrollHeight > el.clientHeight && el.clientHeight > 0) {
                const style = window.getComputedStyle(el);
                if (style.overflowY === 'scroll' || style.overflowY === 'auto') {
                    el.scrollTop = scrollAmount;
                    break;
                }
            }
}
"""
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

        time.sleep(4)
        self.driver.execute_script("document.body.style.zoom='85%'")
        self.driver.execute_script(self.init_scroll_script, self.inital_scroll_amnt)
        self.driver.find_element(By.ID, "main-view").click()
        self.body = self.driver.find_element(By.TAG_NAME, "body")
        time.sleep(4)

    def is_in_viewport(self, element):

        return self.driver.execute_script(
            """ 
            const rect = arguments[0].getBoundingClientRect();
            return (
                rect.top < (window.innerHeight || document.documentElement.clientHeight) &&
                rect.bottom > 0
            );
        """,
            element,
        )

    def scroll(self):
        self.body.send_keys(Keys.PAGE_DOWN)  


    def autoScroll(self):
        random_wait: int

        is_end_visible: bool = False

        while not is_end_visible:
            random_wait = random.randint(5, 14)

            time.sleep(random_wait) 

            self.scroll()

            rec_section = self.driver.find_elements(
                By.CSS_SELECTOR, 'div[data-testid="recommended-track"]'
            )

            is_end_visible = len(rec_section) > 0 and self.is_in_viewport(
                rec_section[0]
            )

            if is_end_visible:
                break

        print("found the end")
        self.driver.quit()  

    def text_reader(self):

        all_text: list = []
        last_title: str = ""
        current_row: int 
        next_row: int


        track_rows = self.driver.find_elements(
            By.CSS_SELECTOR, 'div[data-testid="tracklist-row"]'
        )
        
        track_count_element = self.driver.find_elements(
            By.CSS_SELECTOR, '[aria-rowcount]'
        )
        track_count = track_count_element[1].get_attribute("aria-rowcount")
        print (track_count)

        for row in track_rows:

            title = row.find_element(
                By.CSS_SELECTOR, '[data-testid="internal-track-link"]'
            ).text
            
            if not last_title:
                last_title = title
            elif last_title == title:
                continue

            
            
            artist_elements = row.find_elements(By.CSS_SELECTOR, '[aria-colindex="3"] a')
            artists = ", ".join([a.text for a in artist_elements])

            all_text.append({"Title": title, "Artist": artists})

        df = pd.DataFrame(all_text, columns=["Title", "Artist"])
        df = df.replace(self.replacements, regex=True)

        print(df)
        #return df

    
