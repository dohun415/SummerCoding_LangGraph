# langgraph_main.py

import os
import json
from typing import TypedDict, Annotated, List
from langchain_core.messages import BaseMessage, ToolMessage, HumanMessage, SystemMessage
from langchain_core.prompts import ChatPromptTemplate
from langgraph.graph import StateGraph, END
from langgraph.prebuilt import ToolNode
import Pyro5.api

# 로컬 모듈 및 설정
from config import llm
from tools import process_document, search_web
from quiz_agent import generate_questions, evaluate_answer

# --- 1. 환경 설정 및 원격 서비스 연결 ---
from dotenv import load_dotenv
load_dotenv()

try:
    notion_service = Pyro5.api.Proxy("PYRONAME:notion_service")
    sheets_service = Pyro5.api.Proxy("PYRONAME:sheets_service")
    kakao_service = Pyro5.api.Proxy("PYRONAME:kakao_service")
    print("✅ 모든 원격 서비스(Notion, Sheets, Kakao)에 성공적으로 연결했습니다.")
except Exception as e:
    print(f"🚨 원격 서비스 연결 실패: {e}\n(run_servers.py를 먼저 실행했는지 확인하세요.)")
    exit()

# --- 2. 에이전트 및 도구 정의 ---
tools = [process_document, search_web]
tool_node = ToolNode(tools)
prompt = ChatPromptTemplate.from_messages(
    [("system", "당신은 유능한 AI 비서입니다. 사용자의 요청을 분석하여 주어진 도구를 사용해 내용을 가져와야 합니다."),
     ("placeholder", "{messages}")]
)
model = llm.bind_tools(tools)
agent_runnable = prompt | model

# --- 3. 에이전트 상태 정의 ---
class AgentState(TypedDict):
    messages: Annotated[List[BaseMessage], lambda x, y: x + y]
    content: str
    source: str
    title: str
    page_url: str
    questions: List[dict]
    score: int
    incorrect_answers: list

# --- 4. LangGraph 노드 및 라우터 정의 ---

def agent_node(state: AgentState):
    print("\n--- [Agent] 사용할 도구 결정 중... ---")
    response = agent_runnable.invoke({"messages": state["messages"]})
    return {"messages": [response]}

def prepare_content_node(state: AgentState):
    print("--- [Node] 툴 호출 완료, 학습 콘텐츠 준비 중... ---")
    tool_result = json.loads(state["messages"][-1].content)
    if tool_result.get("error"): return {"content": None}
    return {"content": tool_result.get("content"), "source": tool_result.get("source"), "title": tool_result.get("title")}

def router(state: AgentState):
    if state["messages"][-1].tool_calls: return "call_tool"
    return "end"

def notion_summary_node(state: AgentState):
    print("--- [Node] Notion 서비스 호출 중... ---")
    page_info = notion_service.create_notion_page_with_summary(
        title=state["title"], source=state["source"], summary=state["content"]
    )
    return {"page_url": page_info.get("url") if page_info else "https://www.notion.so"}

def quiz_generation_node(state: AgentState):
    print("--- [Node] 퀴즈 생성 에이전트 호출 ---")
    questions = generate_questions(state["content"], llm)
    return {"questions": questions}

def run_quiz_node(state: AgentState):
    print("--- 📝 퀴즈를 시작하겠습니다 ---")
    questions, score, incorrect_answers = state["questions"], 0, []
    if not questions: return {"score": score, "incorrect_answers": incorrect_answers}
    for i, q_data in enumerate(questions):
        question, correct_answer = q_data["question"], q_data["answer"]
        print(f"\n[질문 {i+1}/{len(questions)}] {question}")
        user_answer = input("> 답변을 입력하세요: ").strip()
        is_correct, _, explanation = evaluate_answer(user_answer, correct_answer)
        print(f"💬 채점 결과: {explanation}")
        if is_correct: score += 1
        else:
            incorrect_answers.append((question, correct_answer))
            sheets_service.record_incorrect_answer(question, correct_answer)
    print("\n--- ✅ 퀴즈가 모두 종료되었습니다. ---")
    return {"score": score, "incorrect_answers": incorrect_answers}

def kakao_notification_node(state: AgentState):
    print("--- [Node] 카카오톡 알림 서비스 호출 ---")
    score_text = f"퀴즈 결과: {state['score']}/{len(state['questions'])}"
    kakao_service.send_kakao_message(
        title=state["title"], score_text=score_text,
        incorrect_answers=state["incorrect_answers"], page_url=state["page_url"]
    )
    return {}

# --- 5. 그래프 생성 및 실행 ---
workflow = StateGraph(AgentState)
workflow.add_node("agent", agent_node)
workflow.add_node("action", tool_node)
workflow.add_node("prepare_content", prepare_content_node)
workflow.add_node("notion_summarizer", notion_summary_node)
workflow.add_node("quiz_generator", quiz_generation_node)
workflow.add_node("quiz_runner", run_quiz_node)
workflow.add_node("kakao_notifier", kakao_notification_node)

workflow.set_entry_point("agent")
workflow.add_conditional_edges("agent", router, {"call_tool": "action", "end": END})
workflow.add_edge("action", "prepare_content")
def check_content(state: AgentState): return "continue" if state.get("content") else "end"
workflow.add_conditional_edges("prepare_content", check_content, {"continue": "notion_summarizer", "end": END})
workflow.add_edge("notion_summarizer", "quiz_generator")
workflow.add_edge("quiz_generator", "quiz_runner")
workflow.add_edge("quiz_runner", "kakao_notifier")
workflow.add_edge("kakao_notifier", END)

app = workflow.compile()


# --- 6. 메인 실행 로직 ---
if __name__ == "__main__":
    print("AI 학습 비서 프로그램에 오신 것을 환영합니다.")
    while True:
        user_input = input("\n> 학습할 파일 경로 또는 주제를 입력하세요 (종료: 'exit'): ")
        if user_input.lower() in ["exit", "quit", "q"]: break
        initial_state = {"messages": [HumanMessage(content=user_input)]}
        app.invoke(initial_state)
        print("\n--- 모든 학습 세션이 완료되었습니다. ---")