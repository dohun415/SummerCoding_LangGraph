# 파일 이름: get_kakao_token.py
import requests
import webbrowser

# --- 1. 여기에 본인의 REST API 키를 붙여넣으세요 ---
REST_API_KEY = "7c9ededac803d3f6136359d71c365848"
REDIRECT_URI = "https://localhost:3000"

# 2. 인가 코드 받기
auth_url = f"https://kauth.kakao.com/oauth/authorize?client_id={REST_API_KEY}&redirect_uri={REDIRECT_URI}&response_type=code&scope=talk_message"
print("웹 브라우저가 열리면 카카오 계정으로 로그인하고 '동의하고 계속하기'를 클릭하세요.")
print("그 후 리다이렉트된 페이지의 주소창에서 'code=' 뒷부분의 값을 복사해야 합니다.")
webbrowser.open(auth_url)

auth_code = input("\n붙여넣을 인가 코드: ").strip()

# 3. 인가 코드로 토큰 받기
token_url = "https://kauth.kakao.com/oauth/token"
payload = {
    "grant_type": "authorization_code",
    "client_id": REST_API_KEY,
    "redirect_uri": REDIRECT_URI,
    "code": auth_code,
}

try:
    r = requests.post(token_url, data=payload)
    token_info = r.json()
    
    if "access_token" in token_info and "refresh_token" in token_info:
        print("\n🎉 토큰 발급 성공!")
        print(f"\nAccess Token: {token_info['access_token']}")
        print(f"\nRefresh Token: {token_info['refresh_token']}")
        print("\n\n이 Refresh Token 값을 복사해서 .env 파일의 KAKAO_REFRESH_TOKEN 변수에 저장하세요.")
    else:
        print("\n🚨 토큰 발급 실패:")
        print(token_info)

except Exception as e:
    print(f"오류 발생: {e}")