# Audit RAG Project

An audit-oriented RAG question answering project skeleton.

## Scope

V1 focuses on:

- Uploading audit-related documents
- Parsing and splitting text
- Storing chunks with metadata
- Retrieval-augmented question answering
- Showing structured answers and citations

## Structure

- `app.py`: main Streamlit entry
- `app_upload.py`: upload and ingestion page
- `app_qa.py`: audit QA page
- `app_admin.py`: knowledge base management page
- `config.py`: project configuration
- `core/`: model and chain layer
- `knowledge/`: ingestion and parsing layer
- `storage/`: vector store and history layer
- `domain/`: schema definitions
- `data/`: raw and processed data
- `db/`: vector DB and chat history
- `tests/`: placeholder tests

## Notes

This is a scaffold. It is not a finished production audit assistant.

## Run

From the project directory:

```bash
streamlit run app.py
```

Then open the pages in the Streamlit sidebar:

- `Upload`
- `QA`
- `Admin`

## Demo Notes

The QA page now targets this answer format:

- `结论`
- `依据`
- `风险提示`
- `参考来源`

Citation display includes:

- source file name
- chunk summary
- metadata such as document type, department, year, chunk id, and page if available

## Data Cleaning

The ingestion flow now performs a lightweight cleaning step before splitting:

- normalize line breaks and spaces
- remove control characters
- remove common page-number noise
- collapse excessive blank lines
- trim line edges
