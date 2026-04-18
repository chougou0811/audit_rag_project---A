from knowledge.splitter_service import SplitterService


def _build_long_text(paragraph_count: int = 24) -> str:
    sections = []
    for index in range(1, paragraph_count + 1):
        sections.append(
            f"Section {index}\n"
            f"This is a structured audit paragraph for inventory control testing. "
            f"It includes responsibilities, procedures, exceptions, and evidence requirements. "
            f"Each paragraph is intentionally long enough to exercise chunk splitting behavior.\n"
        )
    return "\n".join(sections)


def test_splitter_keeps_short_text_unsplit():
    splitter = SplitterService()
    text = "Short audit memo."

    chunks = splitter.split_text(text)

    assert chunks == [text]


def test_splitter_splits_long_text_into_non_empty_chunks():
    splitter = SplitterService()
    text = _build_long_text()

    chunks = splitter.split_text(text)

    assert len(chunks) > 1
    assert all(chunk.strip() for chunk in chunks)


def test_splitter_chunks_stay_within_reasonable_size():
    splitter = SplitterService()
    text = _build_long_text(paragraph_count=32)

    chunks = splitter.split_text(text)

    # Recursive splitting may slightly exceed the configured size on boundary cases,
    # but chunks should stay close to the target window.
    assert max(len(chunk) for chunk in chunks) <= 1200
