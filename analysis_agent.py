# 파일 이름: analysis_agent.py

from langchain_openai import ChatOpenAI
from typing import List

def analyze_weak_points(content: str, incorrect_answers: List[tuple], llm: ChatOpenAI) -> str:
    """
    사용자의 오답 목록을 바탕으로 공통적인 취약점을 분석하고,
    격려와 함께 개인화된 피드백을 생성합니다.
    """
    if not incorrect_answers:
        return "모든 문제를 맞히셨습니다! 완벽하게 이해하셨네요. 정말 대단합니다! 👍"

    # LLM에 전달하기 위해 오답 목록을 문자열로 변환
    incorrect_str = ""
    for q, a in incorrect_answers:
        incorrect_str += f"- 질문: {q}\n- 정답: {a}\n\n"

    prompt = f"""당신은 친절하고 통찰력 있는 학습 코치 AI입니다.
    아래는 사용자가 학습한 원본 내용과, 사용자가 틀린 문제 및 정답 목록입니다.

    [원본 내용 요약]
    {content[:2000]}
    ---
    [사용자가 틀린 문제와 정답]
    {incorrect_str}
    ---
    [지시]
    위 정보를 바탕으로, 사용자가 어떤 부분에서 주로 헷갈려 하는지 '취약점'을 한두 문장으로 분석해주세요.
    분석 결과는 격려하는 말투의 '👩‍🏫 AI 코치 분석'이라는 제목으로 시작해야 합니다.
    예시: "👩‍🏫 AI 코치 분석: 전반적인 개념은 이해하셨지만, 'Volcano 모델'과 같은 구체적인 실행 모델의 작동 방식에 대해 헷갈려 하시는 것 같습니다. 이 부분을 집중적으로 복습해보세요!"
    """
    
    try:
        response = llm.invoke(prompt)
        return response.content
    except Exception as e:
        print(f"🚨 취약점 분석 중 오류 발생: {e}")
        return "취약점 분석 중 오류가 발생했습니다."