
from bs4 import BeautifulSoup
from selenium import webdriver

import re
import time
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.action_chains import ActionChains


def scroll_page(driver, scrolls=5):
    for _ in range(scrolls):
        driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
        time.sleep(2)


def open_comments(driver, post_element):
    try:
        comment_btn = post_element.find_element(
            By.XPATH,
            ".//button[.//span[text()='Comment']]"
        )
        driver.execute_script("arguments[0].scrollIntoView(true);", comment_btn)
        time.sleep(1)
        driver.execute_script("arguments[0].click();", comment_btn)
        time.sleep(3)
        return True
    except:
        return False



def scrape_post_comments(driver, post_element, max_comments=5):
    comments = []

    opened = open_comments(driver, post_element)
    if not opened:
        return comments

    # IMPORTANT: global search, not inside post_element
    comment_elements = driver.find_elements(
        By.CSS_SELECTOR,
        "article.comments-comment-entity"
    )

    for c in comment_elements[:max_comments]:
        comment_data = {}

        try:
            comment_data["commenter_name"] = c.find_element(
                By.CSS_SELECTOR,
                "span.comments-comment-meta__description-title"
            ).text.strip()
        except:
            comment_data["commenter_name"] = None

        try:
            comment_data["comment_text"] = c.find_element(
                By.CSS_SELECTOR,
                "span.comments-comment-item__main-content"
            ).text.strip()
        except:
            comment_data["comment_text"] = None

        try:
            comment_data["commented_at"] = c.find_element(
                By.CSS_SELECTOR,
                "time.comments-comment-meta__data"
            ).text.strip()
        except:
            comment_data["commented_at"] = None

        comments.append(comment_data)

    return comments


from datetime import datetime
def scrape_company_posts(driver, page_slug, max_posts=20):
    posts_url = f"https://www.linkedin.com/company/{page_slug}/posts/"
    driver.get(posts_url)
    time.sleep(5)

    scroll_page(driver, scrolls=6)

    post_elements = driver.find_elements(
        By.CSS_SELECTOR,
        "div.feed-shared-update-v2"
    )

    posts_data = []

    for post in post_elements[:max_posts]:
        post_data = {}

        # Post text
        try:
            post_data["post_text"] = post.find_element(
                By.CSS_SELECTOR,
                "div.feed-shared-update-v2__description"
            ).text.strip()
        except:
            post_data["post_text"] = None

        # Timestamp
        try:
            posted_at = post.find_element(
                By.CSS_SELECTOR,
                "span.update-components-actor__sub-description span[aria-hidden='true']"
            ).text
            post_data["posted_at_raw"] = posted_at.split("•")[0].strip()
        except:
            post_data["posted_at_raw"] = None

        # Engagement counts
        try:
            social_counts = post.find_element(
                By.CSS_SELECTOR,
                "span.social-details-social-counts__reactions-count"
            ).text
            post_data["likes_count"] = int(social_counts.replace(",", ""))
        except:
            post_data["likes_count"] = 0

        try:
            comments_text = post.find_element(
                By.XPATH,
                ".//button[contains(@aria-label,'comment')]"
            ).text
            post_data["comments_count"] = comments_text
        except:
            post_data["comments_count"] = None


        

        # 👉 SCRAPE COMMENTS
        post_data["comments"] = scrape_post_comments(driver,post)

        post_data["scraped_at"] = datetime.utcnow().isoformat()
        posts_data.append(post_data)
        
    return posts_data

