# 파일 경로: services/sheets_service.py
import Pyro5.api
import os
from datetime import datetime
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

SCOPES = ["https://www.googleapis.com/auth/spreadsheets"]

@Pyro5.api.expose
class SheetsService:
    def __init__(self, spreadsheet_id: str):
        self.spreadsheet_id = spreadsheet_id
        self.creds = self._get_credentials()

    def _get_credentials(self):
        creds = None
        if os.path.exists("token.json"):
            creds = Credentials.from_authorized_user_file("token.json", SCOPES)
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                creds.refresh(Request())
            else:
                flow = InstalledAppFlow.from_client_secrets_file("credentials.json", SCOPES)
                creds = flow.run_local_server(port=0)
            with open("token.json", "w") as token:
                token.write(creds.to_json())
        return creds

    def record_incorrect_answer(self, question: str, correct_answer: str):
        try:
            service = build("sheets", "v4", credentials=self.creds)
            today = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            row_data = [today, question, correct_answer]
            service.spreadsheets().values().append(
                spreadsheetId=self.spreadsheet_id, range="A1",
                valueInputOption="USER_ENTERED", body={"values": [row_data]}
            ).execute()
            print(f"[{self.__class__.__name__}] ✅ 오답 노트가 구글 시트에 기록되었습니다.")
            return True
        except HttpError as err:
            print(f"[{self.__class__.__name__}] 🚨 구글 시트 기록 실패: {err}")
            return False