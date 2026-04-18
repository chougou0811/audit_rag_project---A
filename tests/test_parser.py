from knowledge.parser_service import ParserService


class _FakeUploadFile:
    def __init__(self, name: str, content: bytes):
        self.name = name
        self._content = content

    def getvalue(self) -> bytes:
        return self._content


def test_parser_supports_txt_upload():
    parser = ParserService()
    upload = _FakeUploadFile("demo.txt", "audit evidence".encode("utf-8"))

    text = parser.parse_uploaded_file(upload)

    assert text == "audit evidence"


def test_parser_rejects_unsupported_extension():
    parser = ParserService()
    upload = _FakeUploadFile("demo.xlsx", b"binary")

    try:
        parser.parse_uploaded_file(upload)
        assert False, "Expected parser to reject unsupported file types"
    except ValueError as exc:
        assert "Unsupported file type" in str(exc)
