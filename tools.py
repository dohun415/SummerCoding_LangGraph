# 파일 이름: tools.py

from langchain.tools import tool
from document_processor import load_document
from web_processor import get_summary_from_web
from config import llm
import os
from pydantic import BaseModel, Field

# 입력값 설계도는 이전과 동일하게 유지합니다.
class ProcessDocumentInput(BaseModel):
    file_path: str = Field(description="내용을 추출할 로컬 파일의 전체 경로")

class SearchWebInput(BaseModel):
    topic: str = Field(description="웹에서 검색할 주제나 질문")


# 함수의 인자(파라미터)를 Pydantic 모델 객체(args) 대신,
# 모델의 필드 이름(file_path, topic)과 동일한 이름으로 직접 받도록 변경합니다.

@tool(args_schema=ProcessDocumentInput)
def process_document(file_path: str) -> dict:
    """
    사용자의 입력이 명확한 파일 경로일 때 사용합니다.
    PDF, DOCX, HWP 등 다양한 형식의 로컬 파일을 읽어 전체 내용을 텍스트로 추출합니다.
    """
    # 이제 file_path 변수를 직접 사용할 수 있습니다.
    documents = load_document(file_path)
    if documents:
        content = "\n\n".join([doc.page_content for doc in documents])
        title = os.path.basename(file_path)
        return {"content": content, "source": file_path, "title": title}
    else:
        return {"error": "문서 처리 중 오류가 발생했습니다."}

@tool(args_schema=SearchWebInput)
def search_web(topic: str) -> dict:
    """
    사용자의 입력이 파일 경로가 아닌 일반적인 주제나 질문일 때 사용합니다.
    웹을 검색하여 주제에 대한 정보를 찾고 요약합니다.
    """
    # 이제 topic 변수를 직접 사용할 수 있습니다.
    content = get_summary_from_web(topic, llm)
    if content:
        return {"content": content, "source": f"웹 검색: {topic}", "title": topic}
    else:
        return {"error": "웹 검색 중 오류가 발생했습니다."}