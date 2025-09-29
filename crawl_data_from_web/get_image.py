import pandas as pd
import time
import random
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


def get_image_link(driver, product_url):
    try:
        driver.get(product_url)
        img = WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, "img.pdp-mod-common-image"))
        )
        return img.get_attribute('src')
    except Exception as e:
        print(f"Không lấy được ảnh ở {product_url}: {e}")
        return None
