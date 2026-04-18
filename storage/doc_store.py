from pathlib import Path

import config


def save_uploaded_file(uploaded_file) -> Path:
    config.ensure_directories()
    save_path = config.RAW_DATA_DIR / uploaded_file.name
    with open(save_path, "wb") as file:
        file.write(uploaded_file.getvalue())
    return save_path
