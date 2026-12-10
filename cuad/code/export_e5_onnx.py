#!/usr/bin/env python3
"""Export the cached intfloat/e5-base-v2 to ONNX (CPU inference is much
faster under onnxruntime than eager torch on this 1.5-core VM)."""
import torch
from transformers import AutoModel, AutoTokenizer

tok = AutoTokenizer.from_pretrained("intfloat/e5-base-v2")
model = AutoModel.from_pretrained("intfloat/e5-base-v2")
model.eval()


class Wrapper(torch.nn.Module):
    def __init__(self, m):
        super().__init__()
        self.m = m

    def forward(self, input_ids, attention_mask):
        return self.m(input_ids=input_ids,
                      attention_mask=attention_mask).last_hidden_state


enc = tok("passage: hello world", return_tensors="pt")
torch.onnx.export(
    Wrapper(model),
    (enc["input_ids"], enc["attention_mask"]),
    "/home/hatch/workspace/goals/niche-q2-q3-paper-hunt/files/cuad-v5/e5-base-v2.onnx",
    input_names=["input_ids", "attention_mask"],
    output_names=["last_hidden_state"],
    dynamic_axes={"input_ids": {0: "batch", 1: "seq"},
                  "attention_mask": {0: "batch", 1: "seq"},
                  "last_hidden_state": {0: "batch", 1: "seq"}},
    opset_version=14,
    dynamo=False,
)
print("exported e5-base-v2.onnx")
