from datetime import datetime
from db import get_db_connection
from selenium_driver import get_logged_in_driver

import scrape_basic_page_details
import scrape_people_from_company_page
import scrape_company_posts


def scrape_and_store_company(company_name):
    driver = get_logged_in_driver()
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    # ---------- BASIC COMPANY DETAILS ----------
    company_data = scrape_basic_page_details.scrape_basic_page_details(driver, company_name)

    cursor.execute("""
        INSERT INTO companies (
            company_name, company_id, page_url, page_name,
            description, overview, industry, headquarters,
            location, website, founded_year, followers,
            followers_raw, headcount, profile_picture
        ) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
    """, (
        company_name,
        company_data.get("company_id"),
        company_data.get("page_url"),
        company_data.get("page_name"),
        company_data.get("description"),
        company_data.get("overview"),
        company_data.get("industry"),
        company_data.get("headquarters"),
        company_data.get("location"),
        company_data.get("website"),
        company_data.get("founded_year"),
        company_data.get("followers"),
        company_data.get("followers_raw"),
        company_data.get("headcount"),
        company_data.get("profile_picture")
    ))

    conn.commit()
    company_db_id = cursor.lastrowid

    # ---------- EMPLOYEES ----------
    people_data = scrape_people_from_company_page.scrape_people_from_company_page(driver, company_name)

    for p in people_data:
        cursor.execute("""
            INSERT INTO company_employees
            (company_id, name, title, profile_url, extra_info, scraped_at)
            VALUES (%s,%s,%s,%s,%s,%s)
        """, (
            company_db_id,
            p.get("name"),
            p.get("title"),
            p.get("profile_url"),
            p.get("extra_info"),
            datetime.utcnow()
        ))

    # ---------- POSTS & COMMENTS ----------
    posts_data = scrape_company_posts.scrape_company_posts(driver, company_name)

    for post in posts_data:
        cursor.execute("""
            INSERT INTO company_posts
            (company_id, post_text, posted_at_raw, likes_count, comments_count, scraped_at)
            VALUES (%s,%s,%s,%s,%s,%s)
        """, (
            company_db_id,
            post.get("post_text"),
            post.get("posted_at_raw"),
            post.get("likes_count"),
            len(post.get("comments", [])),
            datetime.utcnow()
        ))

        post_id = cursor.lastrowid

        for c in post.get("comments", []):
            cursor.execute("""
                INSERT INTO post_comments
                (post_id, commenter_name, comment_text, commented_at_raw, scraped_at)
                VALUES (%s,%s,%s,%s,%s)
            """, (
                post_id,
                c.get("commenter_name"),
                c.get("comment_text"),
                c.get("commented_at_raw"),
                datetime.utcnow()
            ))

    conn.commit()
    driver.quit()
