import requests
import json
import os
import time
from datetime import datetime

from dotenv import load_dotenv

load_dotenv(".env.secret")

# 크롤링 관련
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from bs4 import BeautifulSoup

# LLM 관련
import openai


# --- 2. 데이터 수집 함수 (Selenium) ---
def get_kbo_schedule_raw(target_date):
    chrome_options = Options()
    chrome_options.add_argument("--headless")  # 창 없이 실행
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    
    driver = webdriver.Chrome(options=chrome_options)
    
    # 2026년 4월 9일 일정 페이지 접속 (필요시 날짜를 dynamic하게 변경 가능)
    url = f"https://m.sports.naver.com/kbaseball/schedule/index?date={target_date}"
    
    print(f"🌐 {target_date} 경기 일정을 가져오는 중...")
    driver.get(url)
    
    # 데이터 로딩 대기
    time.sleep(3) 
    
    soup = BeautifulSoup(driver.page_source, 'html.parser')
    driver.quit()
    
    content = soup.find('div', {'id': 'content'})
    if content:
        return content.get_text(separator='\n', strip=True)
    return "데이터 로드 실패"

# --- 3. 에이전트 메인 로직 (LLM 분석 및 실행) ---
def get_nc_game_info(target_date):
    # A. 데이터 수집
    raw_text = get_kbo_schedule_raw(target_date)
    if raw_text == "데이터 로드 실패":
        print("데이터를 긁어오지 못했습니다.")
        return

    # B. OpenRouter LLM 분석
    print("🧠 LLM이 일정을 분석하고 있습니다...")
    client = openai.OpenAI(
        base_url="https://openrouter.ai/api/v1",
        api_key=os.getenv("OPENROUTER_API_KEY"),
    )

    prompt = f"""
    아래는 네이버 스포츠에서 긁어온 오늘 야구 경기 일정 텍스트야.
    이 내용 중에서 'NC 다이노스'의 경기 정보를 찾아서 딱 요약해줘.
    
    [텍스트 시작]
    {raw_text}
    [텍스트 끝]

    출력 형식:
    - 경기 여부: 있음/없음
    - 대진: 팀1 vs 팀2
    - 시간: HH:MM
    - 선발: 투수1 vs 투수2
    - 장소: 경기장 이름 (텍스트에 정보가 있다면 포함)
    
    만약 NC 경기가 없다면 '오늘 NC 다이노스 경기가 없습니다.'라고만 답해줘.
    """

    try:
        response = client.chat.completions.create(
            model="google/gemini-2.0-flash-001",
            messages=[{"role": "user", "content": prompt}]
        )
        analysis_result = response.choices[0].message.content
        print("\n--- 분석 결과 ---")
        print(analysis_result)
        print("----------------\n")

        return analysis_result

    except Exception as e:
        print(f"오류 발생: {e}")



# --- 실행 ---
if __name__ == "__main__":
    
    today = datetime.now()
    print(get_nc_game_info(f"{today:%Y-%m-%d}"))