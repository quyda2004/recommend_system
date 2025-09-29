import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

link = "https://www.lazada.vn/products/pdp-i2505344505-s12278700411.html"

def get_rating_info(driver):
    try:
        WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, ".pdp-v2-block__rating-questions-summary"))
        )
        rating_elem = driver.find_element(By.CSS_SELECTOR, ".pdp-v2-block__rating-questions-summary")
        # Tìm phần text bên trong (thường có số rating và lượt đánh giá)
        text = rating_elem.text
        # Nếu muốn tách riêng từng phần, dùng code sau:
        import re
        match = re.search(r"(\d\.\d)\((\d+)\)", text)
        if match:
            rating = match.group(1)
            votes = match.group(2)
            return rating, votes
        return text, ""
    except Exception as e:
        print(f"Không lấy được rating: {e}")
        return "", ""

service = Service('chromedriver.exe')
driver = webdriver.Chrome(service=service)
driver.get(link)
time.sleep(3)

rating, votes = get_rating_info(driver)
print("Điểm đánh giá:", rating)
print("Số lượt đánh giá:", votes)

driver.quit()