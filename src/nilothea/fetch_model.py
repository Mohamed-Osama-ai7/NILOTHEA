"""Download the small meaning model (135 MB) once: python -m nilothea.fetch_model

The files are too large for Git. Each one is compared with the checksum in retrieval/embedding.py before it is kept.
"""

import hashlib
import urllib.request

from nilothea.retrieval.embedding import CHECKSUMS, FOLDER

SOURCE = "https://huggingface.co/Xenova/multilingual-e5-small/resolve/761b726dd34fb83930e26aab4e9ac3899aa1fa78/"
PLACES = {"model_quantized.onnx": "onnx/model_quantized.onnx", "tokenizer.json": "tokenizer.json"}


def main() -> None:
    FOLDER.mkdir(parents=True, exist_ok=True)
    for name, wanted in CHECKSUMS.items():
        target = FOLDER / name
        if target.exists() and hashlib.sha256(target.read_bytes()).hexdigest() == wanted:
            print(f"{name}: already here")
            continue
        request = urllib.request.Request(SOURCE + PLACES[name], headers={"User-Agent": "heritage-research-tool/1.0"})
        with urllib.request.urlopen(request, timeout=60) as answer:
            content = answer.read()
        if hashlib.sha256(content).hexdigest() != wanted:
            raise SystemExit(f"{name}: not the file we checked, so it was not kept")
        target.write_bytes(content)
        print(f"{name}: downloaded and checked")


if __name__ == "__main__":
    main()
