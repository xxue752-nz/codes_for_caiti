"""Minimal local runtime for PEFT adapter hot-swap."""

from __future__ import annotations

from dataclasses import dataclass
import os

import torch
from peft import PeftModel
from transformers import AutoModelForCausalLM, AutoTokenizer


@dataclass
class RuntimeConfig:
    base_model: str = os.environ.get("BASE_MODEL", "meta-llama/Llama-3.2-3B-Instruct")
    hf_repo_id: str = os.environ.get("HF_REPO_ID", "xxue752/caiti_best_model")
    max_new_tokens: int = 128
    temperature: float = 0.0
    top_p: float = 0.95


class CaiTIRuntime:
    def __init__(self, cfg: RuntimeConfig | None = None):
        self.cfg = cfg or RuntimeConfig()
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        dtype = torch.bfloat16 if self.device == "cuda" and torch.cuda.is_bf16_supported() else (
            torch.float16 if self.device == "cuda" else torch.float32
        )
        self.tokenizer = AutoTokenizer.from_pretrained(self.cfg.base_model)
        if self.tokenizer.pad_token_id is None:
            self.tokenizer.pad_token = self.tokenizer.eos_token
        self.base = AutoModelForCausalLM.from_pretrained(
            self.cfg.base_model,
            torch_dtype=dtype,
            device_map="auto" if self.device == "cuda" else None,
        )
        self._active_adapter = None
        self.model = self.base

    def activate_adapter(self, adapter_subdir: str) -> None:
        adapter_ref = f"{self.cfg.hf_repo_id}/{adapter_subdir}"
        self.model = PeftModel.from_pretrained(self.base, adapter_ref)
        self.model.eval()
        self._active_adapter = adapter_subdir

    def generate_plain(self, prompt: str, max_new_tokens: int | None = None) -> str:
        """Deterministic generation for classification/reasoner prompts."""
        inputs = self.tokenizer(prompt, return_tensors="pt", truncation=True, max_length=2048, add_special_tokens=False)
        inputs = {k: v.to(self.model.device) for k, v in inputs.items()}
        out_len = max_new_tokens if max_new_tokens is not None else self.cfg.max_new_tokens
        with torch.inference_mode():
            output = self.model.generate(
                **inputs,
                max_new_tokens=out_len,
                do_sample=False,
                pad_token_id=self.tokenizer.pad_token_id,
                eos_token_id=self.tokenizer.eos_token_id,
            )
        new_tokens = output[0, inputs["input_ids"].shape[1] :]
        return self.tokenizer.decode(new_tokens, skip_special_tokens=True).strip()

    def generate(self, system_prompt: str, user_prompt: str, deterministic: bool = True) -> str:
        """Chat-template generation for generative RV modules."""
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ]
        prompt = self.tokenizer.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
        inputs = self.tokenizer(prompt, return_tensors="pt", add_special_tokens=False)
        inputs = {k: v.to(self.model.device) for k, v in inputs.items()}

        kwargs = {
            "max_new_tokens": self.cfg.max_new_tokens,
            "pad_token_id": self.tokenizer.pad_token_id,
            "eos_token_id": self.tokenizer.eos_token_id,
        }
        if deterministic:
            kwargs["do_sample"] = False
        else:
            kwargs["do_sample"] = True
            kwargs["temperature"] = self.cfg.temperature
            kwargs["top_p"] = self.cfg.top_p

        with torch.inference_mode():
            output = self.model.generate(**inputs, **kwargs)
        new_tokens = output[0, inputs["input_ids"].shape[1] :]
        return self.tokenizer.decode(new_tokens, skip_special_tokens=True).strip()
