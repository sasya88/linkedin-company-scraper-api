
from bs4 import BeautifulSoup
from selenium import webdriver


from time import sleep
import re
import time
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.action_chains import ActionChains


def safe_text(driver, by, value):
    try:
        return driver.find_element(by, value).text.strip()
    except:
        return None


def parse_followers(followers_text: str):
    if not followers_text:
        return None
    num = followers_text.lower().replace("followers", "").replace("+", "").strip()
    
    try:
        if "k" in num:
            return int(float(num.replace("k", "")) * 1000)
        elif "m" in num:
            return int(float(num.replace("m", "")) * 1_000_000)
        else:
            return int(num.replace(",", ""))
    except:
        return None


def scrape_basic_page_details(driver, page_id: str):
    url = f"https://www.linkedin.com/company/{page_id}/"
    driver.get(url)

    wait = WebDriverWait(driver, 20)

    # Wait for page name to load (means page is ready)
    wait.until(
        EC.presence_of_element_located(
            (By.CSS_SELECTOR, "h1.org-top-card-summary__title")
        )
    )

    data = {}

    data['company_name'] = page_id
    data["page_url"] = url

    # Page Name
    data["page_name"] = safe_text(
        driver, By.CSS_SELECTOR, "h1.org-top-card-summary__title"
    )

    # Description / Tagline
    data["description"] = safe_text(
        driver, By.CSS_SELECTOR, "p.org-top-card-summary__tagline"
    )

    # Info list items (Industry, Location, Followers)
    info_items = driver.find_elements(
        By.CSS_SELECTOR, ".org-top-card-summary-info-list__info-item"
    )
    info_texts = [i.text.strip() for i in info_items if i.text.strip()]

    data["industry"] = info_texts[0] if len(info_texts) > 0 else None
    data["location"] = info_texts[1] if len(info_texts) > 1 else None

    # Followers
    followers_text = next(
        (i for i in info_texts if "followers" in i.lower()), None
    )
    data["followers_raw"] = followers_text

    data["followers"] = parse_followers(followers_text)

    # Headcount
    try:
        headcount_el = driver.find_element(
            By.CSS_SELECTOR,
            "a.org-top-card-summary-info-list__info-item-link span"
        )
        data["headcount"] = headcount_el.text.strip()
    except:
        data["headcount"] = None

    # LinkedIn Company ID
    try:
        employee_link = driver.find_element(
            By.CSS_SELECTOR,
            "a.org-top-card-summary-info-list__info-item-link"
        ).get_attribute("href")

        match = re.search(r"currentCompany=%5B%22(\d+)%22%5D", employee_link)
        data["company_id"] = match.group(1) if match else None
    except:
        data["company_id"] = None

    # Profile Picture
    try:
        data["profile_picture"] = driver.find_element(
            By.CSS_SELECTOR,
            "img.org-top-card-primary-content__logo"
        ).get_attribute("src")
    except:
        data["profile_picture"] = None


   # about page 

    about_url = f"{url}about/"
    driver.get(about_url)
    time.sleep(3)

    try:
        data["overview"] = driver.find_element(
            By.CSS_SELECTOR,
            "p.break-words.white-space-pre-wrap.t-black--light.text-body-medium"
        ).text.strip()
    except:
        data["overview"] = None

    try:
        website_el = driver.find_element(
            By.XPATH,
            "//dd//a[contains(@href,'http')]"
        )
        data["website"] = website_el.get_attribute("href")
    except:
        data["website"] = None

    try:
        hq_el = driver.find_element(By.XPATH, "//dt[h3[text()='Headquarters']]/following-sibling::dd[1]")
        data["headquarters"] = hq_el.text.strip()
    except:
        data["headquarters"] = None

    # founded problem
    try:
        founded = driver.find_element(
            By.XPATH,
            "//dt[h3[text()='Founded']]/following-sibling::dd[1]"
        ).text.strip()
        data["founded"] = founded
        
    except:
        data["founded"] = None

    return data
