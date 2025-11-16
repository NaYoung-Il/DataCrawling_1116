# 이미지 다운로드 스크립트
import os
import json
import requests
import time
from urllib.parse import urlparse

# 1. 설정
JSON_FILE = "29cm_products_selenium.json"  # 우리가 크롤링한 JSON 파일
IMAGE_DIR = "images"                    # 이미지를 저장할 폴더 이름

# 2. 이미지 저장 폴더 생성 (이미 있으면 통과)
os.makedirs(IMAGE_DIR, exist_ok=True)

# 3. JSON 파일 열기
print(f"'{JSON_FILE}' 파일을 읽어옵니다...")
with open(JSON_FILE, 'r', encoding='utf-8') as f:
    crawled_data = json.load(f)

print(f"총 {len(crawled_data)}개의 상품 데이터 확인. 다운로드를 시작합니다...")

# 4. 각 상품을 순회하며 이미지 다운로드
for i, product in enumerate(crawled_data):
    
    thumbnail_url = product.get("thumbnail_url")
    product_page_url = product.get("product_page_url")
    
    # URL이 없으면 건너뛰기
    if not thumbnail_url or not product_page_url:
        print(f"[{i+1}/{len(crawled_data)}] URL 정보가 없어 스킵합니다.")
        continue

    try:
        # 5. 파일명 생성 (LMM 학습을 위해 '상품ID'로 저장하는 것이 가장 좋음)
        # URL에서 쿼리 파라미터(?...)를 제거하고 순수 상품ID만 추출
        product_url_parts = urlparse(product_page_url)
        # 예: https://shop.29cm.co.kr/product/2123456 -> '2123456'
        product_id = product_url_parts.path.split('/')[-1]
        
        # 6. 이미지 확장자(jpg, png) 추출
        # 예: .../cover_500.jpg?format=jpg -> '.jpg'
        path = urlparse(thumbnail_url).path
        extension = os.path.splitext(path)[1] # (.jpg)
        if not extension:
            extension = ".jpg" # 확장자가 없으면 .jpg로 통일
            
        # 7. 최종 파일 경로
        filename = f"{product_id}{extension}"
        filepath = os.path.join(IMAGE_DIR, filename)
        
        # 8. 이미 파일이 있으면 다시 받지 않음 (이어하기 기능)
        if os.path.exists(filepath):
            print(f"[{i+1}/{len(crawled_data)}] 이미 존재: {filename} (스킵)")
            continue

        # 9. 이미지 다운로드 (requests 사용)
        response = requests.get(thumbnail_url)
        response.raise_for_status() # 오류가 났으면 여기서 멈춤
        
        # 10. 파일로 저장 (바이너리 'wb' 모드)
        # 이미지는 바이너리 데이터이므로, 'wb' 모드를 사용해야 함.
        with open(filepath, 'wb') as img_file:
            img_file.write(response.content)
            
        print(f"[{i+1}/{len(crawled_data)}] 다운로드 성공: {filename}")
        
        # 11. 서버에 부담을 주지 않도록 잠시 대기
        time.sleep(0.1) 

    except requests.exceptions.RequestException as e:
        print(f"[{i+1}/{len(crawled_data)}] 다운로드 실패: {thumbnail_url} (에러: {e})")
    except Exception as e:
        print(f"[{i+1}/{len(crawled_data)}] 처리 중 알 수 없는 오류: {e}")

print("\n--- 모든 이미지 다운로드 완료! ---")