"""Text embeddings from all-MiniLM-L6-v2, run with ONNX Runtime.

This gives the same vectors as sentence-transformers without loading PyTorch,
which does not fit in 512 MB of memory. Nothing is loaded until encode() runs.
"""
import os
from functools import lru_cache

import numpy as np


MODEL_REPO = "sentence-transformers/all-MiniLM-L6-v2"
MODEL_REVISION = "1110a243fdf4706b3f48f1d95db1a4f5529b4d41"
MODEL_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "models")
MAX_TOKENS = 256


def get_model_file(name):
    """Return a local model file, downloading it only the first time."""
    path = os.path.join(MODEL_DIR, *name.split("/"))
    if os.path.exists(path):
        return path

    from huggingface_hub import hf_hub_download

    return hf_hub_download(
        MODEL_REPO, name, revision=MODEL_REVISION, local_dir=MODEL_DIR
    )


@lru_cache(maxsize=1)
def load_model():
    import onnxruntime
    from tokenizers import Tokenizer

    tokenizer = Tokenizer.from_file(get_model_file("tokenizer.json"))
    tokenizer.no_padding()
    tokenizer.enable_truncation(MAX_TOKENS)

    # One thread and no memory arena keep usage low on small servers
    options = onnxruntime.SessionOptions()
    options.intra_op_num_threads = 1
    options.inter_op_num_threads = 1
    options.enable_cpu_mem_arena = False

    session = onnxruntime.InferenceSession(
        get_model_file("onnx/model.onnx"),
        options,
        providers=["CPUExecutionProvider"]
    )

    return tokenizer, session


def encode(texts):
    """Return one normalized vector per text."""
    tokenizer, session = load_model()
    vectors = []

    # One at a time, so memory does not grow with the number of texts
    for text in texts:
        ids = np.array([tokenizer.encode(text).ids], dtype=np.int64)
        tokens = session.run(None, {
            "input_ids": ids,
            "attention_mask": np.ones_like(ids),
            "token_type_ids": np.zeros_like(ids)
        })[0][0]

        vector = tokens.mean(axis=0)
        vectors.append(vector / np.linalg.norm(vector))

    return np.array(vectors)
