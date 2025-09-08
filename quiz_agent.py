
from langchain_openai import ChatOpenAI
from typing import List
from config import llm

# LangChain의 V1 호환성 모듈 대신, 최신 Pydantic V2를 직접 import 합니다.
from pydantic import BaseModel, Field

class QuizItem(BaseModel):
    question: str = Field(description="생성된 퀴즈 질문")
    answer: str = Field(description="해당 질문에 대한 간결한 정답")

class QuizSet(BaseModel):
    quizzes: List[QuizItem] = Field(description="생성된 [질문, 정답] 쌍의 리스트")


def generate_questions(content: str, llm: ChatOpenAI, num_questions: int = 3) -> list:
    print("퀴즈 질문과 정답을 생성 중입니다...")
    prompt = f"""다음 내용을 바탕으로, 사용자의 이해도를 확인할 수 있는 핵심적인 질문과 그에 대한 간결한 정답을 정확히 '{num_questions}'개 생성해주세요.
    결과는 반드시 JSON 형식으로만 출력해야 합니다.

    ---
    [내용]
    {content[:6000]}
    ---
    """
    try:
        # Pydantic V2 모델을 사용하면, LLM이 JSON 스키마를 더 잘 이해하여 안정성이 향상됩니다.
        structured_llm = llm.with_structured_output(QuizSet)
        response = structured_llm.invoke(prompt)
        quiz_data = [quiz.dict() for quiz in response.quizzes]
        return quiz_data
    except Exception as e:
        print(f"🚨 퀴즈 생성 중 오류 발생: {e}")
        return []

def evaluate_answer(user_answer: str, correct_answer: str) -> tuple[bool, str, str]:
    print("답변을 채점 중입니다...")
    prompt = f"""[지시]
1. '사용자 답변'이 '정답'과 의미적으로 일치하는지 평가하세요.
2. 답변의 첫 줄에는 '정답입니다.' 또는 '틀렸습니다.'만 적어주세요.
3. 세 번째 줄부터는 그 이유를 친절하게 설명해주세요.

[정답]
{correct_answer}
---
[사용자 답변]
{user_answer}
"""
    try:
        explanation = llm.invoke(prompt).content.strip()
        is_correct = "정답" in explanation.split('\n')[0]
        return is_correct, correct_answer, explanation
    except Exception as e:
        print(f"🚨 채점 중 오류 발생: {e}")
        return False, correct_answer, "채점 중 오류가 발생했습니다."