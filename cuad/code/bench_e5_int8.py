#!/usr/bin/env python3
"""Quantize the exported E5 ONNX model to int8 (dynamic) and benchmark
fp32 vs int8 throughput on one batch of 32x512, to decide which to use
for the baseline run. Also checks int8 vs fp32 embedding closeness."""
import time

import numpy as np
import onnxruntime as ort
from onnxruntime.quantization import QuantType, quantize_dynamic

SRC = "/home/hatch/workspace/goals/niche-q2-q3-paper-hunt/files/cuad-v5/e5-base-v2.onnx"
DST = "/home/hatch/workspace/goals/niche-q2-q3-paper-hunt/files/cuad-v5/e5-base-v2-int8.onnx"

print("quantizing ...", flush=True)
quantize_dynamic(SRC, DST, weight_type=QuantType.QInt8)
print("quantized", flush=True)

rng = np.random.default_rng(0)
ids = rng.integers(100, 30000, size=(32, 512)).astype(np.int64)
attn = np.ones((32, 512), dtype=np.int64)


def bench(path, iters=3):
    so = ort.SessionOptions()
    so.intra_op_num_threads = 2
    so.inter_op_num_threads = 1
    sess = ort.InferenceSession(path, so, providers=["CPUExecutionProvider"])
    # warmup
    sess.run(["last_hidden_state"], {"input_ids": ids, "attention_mask": attn})
    t0 = time.time()
    for _ in range(iters):
        out = sess.run(["last_hidden_state"],
                       {"input_ids": ids, "attention_mask": attn})[0]
    dt = (time.time() - t0) / iters
    return dt, out


t32, out32 = bench(SRC)
print(f"fp32: {t32:.2f}s per 32x512 batch", flush=True)
t8, out8 = bench(DST)
print(f"int8: {t8:.2f}s per 32x512 batch  (speedup {t32 / t8:.2f}x)", flush=True)
# closeness: mean-pooled cosine between fp32 and int8 outputs
m32 = out32.mean(axis=1)
m8 = out8.mean(axis=1)
m32 = m32 / np.linalg.norm(m32, axis=1, keepdims=True)
m8 = m8 / np.linalg.norm(m8, axis=1, keepdims=True)
cos = (m32 * m8).sum(axis=1)
print(f"mean-pooled fp32-vs-int8 cosine: mean {cos.mean():.4f} "
      f"min {cos.min():.4f}", flush=True)
