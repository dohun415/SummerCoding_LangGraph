# 파일 이름: web_processor.py

import os
from langchain_openai import ChatOpenAI
# 구글 API 클라이언트 라이브러리
from googleapiclient.discovery import build

def get_summary_from_web(topic: str, llm: ChatOpenAI) -> str | None:
    """Google Custom Search API를 사용하여 웹을 검색하고 결과를 요약합니다."""
    print(f"'{topic}'에 대한 Google 웹 검색을 시작합니다...")
    try:
        # 1. .env 파일에서 API 키와 검색엔진 ID를 가져옵니다.
        api_key = os.getenv("GOOGLE_API_KEY")
        cse_id = os.getenv("GOOGLE_CSE_ID")
        
        if not all([api_key, cse_id]):
            print("🚨 .env 파일에 GOOGLE_API_KEY와 GOOGLE_CSE_ID를 설정해주세요.")
            return None

        # 2. Google Custom Search 서비스 객체를 생성합니다.
        service = build("customsearch", "v1", developerKey=api_key)
        
        # 3. 검색을 실행하고 결과를 받습니다. (상위 3개)
        result = service.cse().list(q=topic, cx=cse_id, num=3).execute()
        
        # 4. 검색 결과에서 텍스트(snippet)만 추출합니다.
        snippets = [item['snippet'] for item in result.get('items', [])]

        if not snippets:
            print("🚨 웹에서 관련 정보를 찾지 못했습니다.")
            return None

        context = "\n\n".join(snippets)
        summary_prompt = f"""다음은 '{topic}'에 대한 웹 검색 결과입니다.
        이 내용을 바탕으로 주제에 대한 핵심 정보를 3~4개의 문단으로 상세하게 요약해주세요.

        ---
        {context} 
        ---
        """
        summary = llm.invoke(summary_prompt).content
        return summary
    except Exception as e:
        print(f"🚨 웹 처리 중 오류 발생: {e}")
        return None