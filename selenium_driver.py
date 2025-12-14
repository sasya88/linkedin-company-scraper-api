from selenium import webdriver
from selenium.webdriver.common.by import By
from dotenv import load_dotenv
import os
from time import sleep

load_dotenv()

def get_logged_in_driver():
    driver = webdriver.Chrome()
    driver.get("https://www.linkedin.com/login")

    sleep(2)

    driver.find_element(By.ID, "username").send_keys(os.getenv("EMAIL"))
    driver.find_element(By.ID, "password").send_keys(os.getenv("PASSWORD"))
    driver.find_element(By.ID, "password").submit()

    sleep(5)  # wait for login
    return driver
