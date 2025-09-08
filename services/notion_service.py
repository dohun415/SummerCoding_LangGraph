# 파일 경로: services/notion_service.py
import Pyro5.api
from notion_client import Client
import time

@Pyro5.api.expose
class NotionService:
    def __init__(self, token: str, parent_page_id: str):
        self.notion = Client(auth=token)
        self.parent_page_id = parent_page_id

    def _split_text(self, text, limit=2000):
        chunks = []
        while len(text) > limit:
            pos = text.rfind('\n', 0, limit)
            if pos == -1: pos = limit
            chunks.append(text[:pos])
            text = text[pos:]
        chunks.append(text)
        return chunks

    def create_notion_page_with_summary(self, title: str, source: str, summary: str):
        children_blocks = [
            {"type": "paragraph", "paragraph": {"rich_text": [{"type": "text", "text": {"content": "출처: "}, "annotations": {"bold": True}}, {"type": "text", "text": {"content": source}}]}},
            {"type": "paragraph", "paragraph": {"rich_text": [{"type": "text", "text": {"content": "내용 요약:"}, "annotations": {"bold": True, "underline": True}}]}}
        ]
        for chunk in self._split_text(summary):
            children_blocks.append({"type": "paragraph", "paragraph": {"rich_text": [{"type": "text", "text": {"content": chunk.strip()}}]}})
        
        # [수정] 내용과 퀴즈 사이에 시각적인 구분을 위해 구분선을 추가합니다.
        children_blocks.append({
            "object": "block",
            "type": "divider",
            "divider": {}
        })

        try:
            new_page = self.notion.pages.create(
                parent={"page_id": self.parent_page_id},
                properties={"title": {"title": [{"text": {"content": f"📄 {title}"}}]}},
                children=children_blocks
            )
            print(f"[{self.__class__.__name__}] ✅ Notion 초고 페이지 생성 완료")
            return {"url": new_page.get("url"), "page_id": new_page.get("id")}
        except Exception as e:
            print(f"[{self.__class__.__name__}] 🚨 Notion 페이지 생성 실패: {e}")
            return None

    def read_page_content(self, page_id: str) -> str:
        try:
            blocks = self.notion.blocks.children.list(block_id=page_id)["results"]
            content = ""
            for block in blocks:
                if block["type"] == "paragraph":
                    for rich_text in block["paragraph"]["rich_text"]:
                        content += rich_text["plain_text"]
            print(f"[{self.__class__.__name__}] 📖 Notion 페이지 내용 읽기 완료")
            return content
        except Exception as e:
            print(f"[{self.__class__.__name__}] 🚨 Notion 페이지 읽기 실패: {e}")
            return ""
            
    def update_page_content(self, page_id: str, new_summary: str):
        try:
            existing_blocks = self.notion.blocks.children.list(block_id=page_id)["results"]
            block_ids_to_delete = [block["id"] for block in existing_blocks]

            for block_id in block_ids_to_delete:
                self.notion.blocks.delete(block_id=block_id)
                time.sleep(0.4)
            
            new_blocks = []
            for chunk in self._split_text(new_summary):
                new_blocks.append({"type": "paragraph", "paragraph": {"rich_text": [{"type": "text", "text": {"content": chunk.strip()}}]}})
            
            # [수정] 업데이트 시에도 구분선을 추가합니다.
            new_blocks.append({
                "object": "block",
                "type": "divider",
                "divider": {}
            })

            self.notion.blocks.children.append(block_id=page_id, children=new_blocks)
            print(f"[{self.__class__.__name__}] ✏️ Notion 페이지 내용 업데이트 완료")
            return True
        except Exception as e:
            print(f"[{self.__class__.__name__}] 🚨 Notion 페이지 업데이트 실패: {e}")
            return False