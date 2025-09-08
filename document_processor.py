from langchain_community.document_loaders import PyPDFLoader, Docx2txtLoader, UnstructuredFileLoader

def load_document(filepath: str):
    """파일 확장자를 감지하여 적절한 로더를 사용해 문서를 불러옵니다."""
    try:
        ext = "." + filepath.rsplit('.', 1)[1].lower()
        if ext == ".pdf":
            loader = PyPDFLoader(filepath)
        elif ext == ".docx":
            loader = Docx2txtLoader(filepath)
        else:
            loader = UnstructuredFileLoader(filepath)
        documents = loader.load()
        print(f"✅ 문서 로딩 완료: {filepath}")
        return documents
    except Exception as e:
        print(f"🚨 문서 로딩 중 오류 발생: {e}")
        return None