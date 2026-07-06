import os
import config


def load_documents():
    docs = []
    for filename in os.listdir(config.DOCS_FOLDER):
        if filename.endswith(".txt"):
            path = os.path.join(config.DOCS_FOLDER, filename)
            with open(path, "r", encoding="utf-8") as f:
                docs.append((filename, f.read()))
    return docs