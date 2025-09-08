# 파일 경로: run_servers.py

import os
from dotenv import load_dotenv
import Pyro5.api

# 우리가 만든 서비스들을 불러옵니다.
from services.notion_service import NotionService
from services.sheets_service import SheetsService
from services.kakao_service import KakaoService

if __name__ == "__main__":
    load_dotenv()
    
    # 환경 변수에서 설정값 불러오기
    notion_token = os.getenv("NOTION_API_KEY")
    notion_page_id = os.getenv("NOTION_PAGE_ID")
    google_sheet_id = os.getenv("GOOGLE_SHEET_ID")
    kakao_api_key = os.getenv("KAKAO_API_KEY")
    kakao_refresh_token = os.getenv("KAKAO_REFRESH_TOKEN")

    # 서비스 데몬(실행기) 시작
    daemon = Pyro5.api.Daemon()
    # 실행 중인 네임서버를 찾습니다.
    ns = Pyro5.api.locate_ns()

    # 각 서비스를 객체로 만들고 데몬에 등록
    notion_service = NotionService(token=notion_token, parent_page_id=notion_page_id)
    uri_notion = daemon.register(notion_service)
    ns.register("notion_service", uri_notion)
    print("Notion 서비스가 대기 중입니다...")

    sheets_service = SheetsService(spreadsheet_id=google_sheet_id)
    uri_sheets = daemon.register(sheets_service)
    ns.register("sheets_service", uri_sheets)
    print("Google Sheets 서비스가 대기 중입니다...")

    kakao_service = KakaoService(api_key=kakao_api_key, refresh_token=kakao_refresh_token)
    uri_kakao = daemon.register(kakao_service)
    ns.register("kakao_service", uri_kakao)
    print("KakaoTalk 서비스가 대기 중입니다...")
    
    # 모든 서비스가 외부 요청을 받을 수 있도록 루프 시작
    print("\n모든 서비스가 성공적으로 시작되었습니다. 이제 다른 터미널에서 클라이언트(langgraph_main.py)를 실행하세요.")
    daemon.requestLoop()