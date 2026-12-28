"""Sentence vectors from multilingual-e5-small, run on this computer. No question leaves it.

Model: intfloat/multilingual-e5-small, MIT licence, ONNX copy by Xenova, revision 761b726.
"""

import hashlib
import os
from functools import lru_cache
from pathlib import Path

import numpy as np

FOLDER = Path(os.environ.get("NILOTHEA_EMBEDDINGS", Path(__file__).resolve().parents[3] / "models" / "e5"))
CHECKSUMS = {
    "model_quantized.onnx": "f80102d3f2a1229f387d3c81909990d8945513e347b0eab049f7de3c6f98c193",
    "tokenizer.json": "0b44a9d7b51c3c62626640cda0e2c2f70fdacdc25bbbd68038369d14ebdf4c39",
}
NAME = "multilingual-e5-small (int8)"


class E5:
    def __init__(self, folder: Path = FOLDER):
        import onnxruntime as ort
        from tokenizers import Padding, Tokenizer, Truncation

        for name, wanted in CHECKSUMS.items():
            if hashlib.sha256((folder / name).read_bytes()).hexdigest() != wanted:
                raise RuntimeError(f"{name} is not the file we checked")
        tokenizer = Tokenizer.from_file(str(folder / "tokenizer.json"))
        tokenizer.truncation = Truncation(max_length=128)
        tokenizer.padding = Padding(pad_id=1, pad_token="<pad>")
        self._tokenizer = tokenizer.compile()
        self._session = ort.InferenceSession(folder / "model_quantized.onnx", providers=["CPUExecutionProvider"])
        self._inputs = {i.name for i in self._session.get_inputs()}

    def __call__(self, texts: list[str]) -> list[list[float]]:
        rows: list[list[float]] = []
        for start in range(0, len(texts), 32):
            batch = self._tokenizer.encode_batch([f"query: {t}" for t in texts[start : start + 32]])
            ids = np.array([b.ids for b in batch], dtype=np.int64)
            mask = np.array([b.attention_mask for b in batch], dtype=np.int64)
            feed = {"input_ids": ids, "attention_mask": mask, "token_type_ids": np.zeros_like(ids)}
            hidden = self._session.run(None, {k: v for k, v in feed.items() if k in self._inputs})[0]
            summed = (hidden * mask[..., None]).sum(1) / mask.sum(1, keepdims=True)
            rows += (summed / np.linalg.norm(summed, axis=1, keepdims=True)).tolist()
        return rows


@lru_cache
def embedder() -> E5 | None:
    """None when the model is not on this computer: the rules and the ready-made questions still work."""
    return E5() if all((FOLDER / name).exists() for name in CHECKSUMS) else None
