# 파일 경로: services/kakao_service.py
import Pyro5.api
import requests
import json
import os

@Pyro5.api.expose
class KakaoService:
    def __init__(self, api_key: str, refresh_token: str):
        self.api_key = api_key
        self.refresh_token = refresh_token

    def send_kakao_message(self, title: str, score_text: str, incorrect_answers: list, page_url: str):
        # --- 1. 메시지 내용 만들기 ---
        message_text = f"🎉 학습 완료: {title}\n- {score_text}\n\n"
        if incorrect_answers:
            message_text += "📝 오답 노트\n"
            for q, a in incorrect_answers:
                message_text += f"질문: {q}\n정답: {a}\n\n"
        
        # [수정] 아래의 텍스트 링크 부분을 삭제합니다.
        # message_text += f"🔗 Notion 정리 페이지:\n{page_url}"

        # --- 2. 카카오톡 API로 전송 ---
        url = "https://kauth.kakao.com/oauth/token"
        data = {"grant_type": "refresh_token", "client_id": self.api_key, "refresh_token": self.refresh_token}
        response = requests.post(url, data=data)
        tokens = response.json()
        
        if "access_token" not in tokens:
            print(f"[{self.__class__.__name__}] 🚨 카카오톡 토큰 발급 실패")
            return
        
        headers = {"Authorization": f"Bearer {tokens['access_token']}"}
        template = {
            "object_type": "text",
            "text": message_text.strip(), # 마지막 줄바꿈 제거를 위해 strip() 추가
            "link": {"web_url": page_url},
            "button_title": "Notion 페이지 열기"
        }
        url = "https://kapi.kakao.com/v2/api/talk/memo/default/send"
        
        try:
            response = requests.post(url, headers=headers, data={"template_object": json.dumps(template)})
            if response.status_code == 200:
                print(f"[{self.__class__.__name__}] ✅ 카카오톡 메시지를 성공적으로 보냈습니다.")
        except Exception as e:
            print(f"[{self.__class__.__name__}] 🚨 카카오톡 메시지 전송 중 오류 발생: {e}")