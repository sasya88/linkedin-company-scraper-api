
from bs4 import BeautifulSoup
from selenium import webdriver

import re
import time
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.action_chains import ActionChains

def scrape_people_from_company_page(driver, page_slug, max_people=20):
    people = []

    url = f"https://www.linkedin.com/company/{page_slug}/people/"
    driver.get(url)
    time.sleep(4)

    # Scroll to load more profiles
    for _ in range(3):
        driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
        time.sleep(2)

    cards = driver.find_elements(
        By.CSS_SELECTOR,
        "li.org-people-profile-card__profile-card-spacing"
    )

    print(" Found people cards:", len(cards))

    for card in cards[:max_people]:
        person = {}

        # Name
        try:
            person["name"] = card.find_element(
                By.CSS_SELECTOR,
                "div.artdeco-entity-lockup__title div"
            ).text.strip()
        except:
            person["name"] = None

        # Title / Role
        try:
            person["title"] = card.find_element(
                By.CSS_SELECTOR,
                "div.artdeco-entity-lockup__subtitle div"
            ).text.strip()
        except:
            person["title"] = None

        # Profile URL
        try:
            person["profile_url"] = card.find_element(
                By.CSS_SELECTOR,
                "a[data-test-app-aware-link]"
            ).get_attribute("href").split("?")[0]
        except:
            person["profile_url"] = None

        # Followers / extra info (optional)
        try:
            person["extra_info"] = card.find_element(
                By.CSS_SELECTOR,
                "span.t-12"
            ).text.strip()
        except:
            person["extra_info"] = None

        people.append(person)

    return people
