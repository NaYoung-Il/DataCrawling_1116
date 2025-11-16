# 29CM 데이터 크롤링 (Selenium 이용 (설치 필요))
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time
import json

# 수집할 총 페이지 수 설정
TOTAL_PAGES = 100

# 1. 크롤링 대상 기본 URL (페이지 번호 제외)
base_url = "https://shop.29cm.co.kr/category/list?categoryLargeCode=272100100"

# 2. 브라우저 옵션 설정
chrome_options = Options()
# chrome_options.add_argument("--headless")
chrome_options.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/5.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
chrome_options.add_argument("--disable-gpu")

# 3. 브라우저 실행
print("Selenium WebDriver를 시작합니다...")
driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=chrome_options)

crawled_data = []

try:
    # 페이지 번호를 바꿔가며 반복하는 '외부 for 루프'
    for page_num in range(1, TOTAL_PAGES + 1):

        # 현재 페이지 URL 조립
        current_url = f"{base_url}&page={page_num}"
        
        print(f"\n--- {page_num} 페이지 크롤링 시작 ---")
        print(f"URL: {current_url}")
        
        driver.get(current_url)
        
        try:
            # 4. 페이지 로드 대기 (WebDriverWait)
            print("페이지 로드 대기 중... (최대 10초)")
            wait = WebDriverWait(driver, 10)
            
            # 5. 상품 목록 <ul>과 그 안의 <li> 찾기
            product_list_ul = wait.until(
                EC.presence_of_element_located((By.CSS_SELECTOR, "ul.css-1qmfc4p"))
            )
            print("상품 목록(ul)을 찾았습니다.")
            
            items = product_list_ul.find_elements(By.TAG_NAME, "li")
            print(f"총 {len(items)}개의 상품을 찾았습니다.")
        
        except Exception as e:
            print(f"상품 목록(UL/LI)을 찾는 중 오류 발생(타임아웃): {e}")
            continue # 이 페이지는 건너뛰고 다음 페이지로 이동
        
        # 6. '구조적 셀렉터'로 데이터 추출
        for item in items:
            try:
                # <a> 태그 (상품 링크)
                link_tag = item.find_element(By.CSS_SELECTOR, "li > div > a")
                product_url = link_tag.get_attribute('href')

                # <img> 태그 (이미지 URL)
                img_tag = item.find_element(By.TAG_NAME, "img")
                img_url = img_tag.get_attribute('src')
                
                # 텍스트 정보가 담긴 컨테이너 
                text_container = item.find_element(By.CSS_SELECTOR, "li > div > div > div")

                # 브랜드명 
                brand_tag = text_container.find_element(By.CSS_SELECTOR, "div > a:nth-of-type(1) > span")
                brand = brand_tag.text.strip()

                # 상품명 
                title_tag = text_container.find_element(By.CSS_SELECTOR, "div > a:nth-of-type(2)")
                title = title_tag.text.strip()
                
                # 가격 
                price_tag = text_container.find_element(By.CSS_SELECTOR, "a:nth-of-type(1) > div > p")
                price = price_tag.text.strip() 

                product_info = {
                    "brand": brand,
                    "title": title,
                    "price": price,
                    "thumbnail_url": img_url,
                    "product_page_url": product_url 
                }
                crawled_data.append(product_info)

            except Exception as e:
                # 오류가 발생한 아이템을 스킵하고 로그를 남김
                print(f"개별 아이템 처리 중 오류 발생 (스킵): {e}")
                continue

    # 7. JSON 파일로 저장
    with open("29cm_products_selenium.json", "w", encoding="utf-8") as f:
        json.dump(crawled_data, f, ensure_ascii=False, indent=4)
            
    print(f"\n--- 크롤링 최종 완료! ---")
    print(f"총 {len(crawled_data)}개의 데이터를 29cm_products_total.json 파일에 저장했습니다.")
    print("--- 첫 3개 데이터 예시 ---")
    print(json.dumps(crawled_data[:3], ensure_ascii=False, indent=4))


except Exception as e:
    print(f"전체 프로세스 오류: {e}")

finally:
    # 8. 브라우저 종료
    driver.quit()
    print("WebDriver를 종료합니다.")