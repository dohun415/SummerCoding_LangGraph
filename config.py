# 파일 이름: config.py

import os
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI

# .env 파일에서 환경 변수를 로드합니다.
load_dotenv()

# LLM 객체를 여기서 단 한 번만 생성하여 프로젝트 전체에서 공유합니다.
llm = ChatOpenAI(
    model="gpt-4o", 
    openai_api_key=os.getenv("OPENAI_API_KEY"), 
    temperature=0.3
)