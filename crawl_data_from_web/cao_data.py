import pandas as pd
import time
import random
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

def fix_lazada_link(link):
    if link is None:
        return None
    link = link.strip(" \t\n\r")
    if link.endswith('/'):
        link = link[:-1]
    if not link.endswith('.html'):
        link += '.html'
    return link

def get_image_link(driver, link):
    try:
        driver.get(link)
        img = WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, "img.pdp-mod-common-image"))
        )
        return img.get_attribute('src')
    except Exception as e:
        print(f"Không lấy được ảnh ở {link}: {e}")
        return None

def get_sale_price(driver, link):
    try:
        driver.get(link)
        WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, "span.pdp-v2-product-price-content-salePrice-amount"))
        )
        price_elem = driver.find_element(By.CSS_SELECTOR, "span.pdp-v2-product-price-content-salePrice-amount")
        return price_elem.text
    except Exception as e:
        print(f"Không lấy được giá bán ở {link}: {e}")
        return ""

def get_rating_info(driver, link):
    try:
        driver.get(link)
        WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, ".pdp-v2-block__rating-questions-summary"))
        )
        rating_elem = driver.find_element(By.CSS_SELECTOR, ".pdp-v2-block__rating-questions-summary")
        import re
        match = re.search(r"(\d\.\d)\((\d+)\)", rating_elem.text)
        if match:
            rating = match.group(1)
            votes = match.group(2)
            return rating, votes
        return rating_elem.text, ""
    except Exception as e:
        print(f"Không lấy được rating ở {link}: {e}")
        return "", ""

# Khởi tạo selenium driver lấy danh sách sản phẩm
service = Service('chromedriver.exe')
driver = webdriver.Chrome(service=service)
driver.get("https://www.lazada.vn/tag/l%C3%A0m-%C4%91%E1%BA%B9p/?q=l%C3%A0m%20%C4%91%E1%BA%B9p&catalog_redirect_tag=true")
time.sleep(random.uniform(15, 20))

# Lấy toàn bộ link và title sản phẩm trên trang
elems = driver.find_elements(By.CSS_SELECTOR, ".RfADt [href]")
links = [fix_lazada_link(elem.get_attribute("href")) for elem in elems]
titles = [elem.get_attribute("title") for elem in elems]

driver.quit()

# Chuẩn bị lưu dữ liệu
image_links = []
prices = []
ratings = []
votes = []

service = Service('chromedriver.exe')
driver = webdriver.Chrome(service=service)

for i, link in enumerate(links):
    print(f"Đang lấy sản phẩm {i+1}/{len(links)}: {link}")
    img_link = get_image_link(driver, link)
    price = get_sale_price(driver, link)
    rating, vote = get_rating_info(driver, link)

    image_links.append(img_link)
    prices.append(price)
    ratings.append(rating)
    votes.append(vote)

    print(f"Ảnh: {img_link}")
    print(f"Giá: {price}")
    print(f"Rating: {rating} ({vote} lượt đánh giá)")

    if img_link is None:
        print("\n>>> STOP: Có thể bị CAPTCHA! Mở trình duyệt thật vào Lazada, xác thực robot, rồi nhấn Enter để tiếp tục.")
        input("Nhấn Enter sau khi đã xác thực robot trên trình duyệt thật...")
    else:
        time.sleep(random.uniform(7, 12))

driver.quit()

data = {
    "title": titles,
    "link": links,
    "image_link": image_links,
    "price": prices,
    "rating": ratings,
    "votes": votes
}

df = pd.DataFrame(data)
df.to_csv("lazada_all_products.csv", index=False, encoding='utf-8-sig')
print("Đã lưu xong ra file lazada_all_products.csv!")
