# backend/utils/llm.py
import os
from typing import Literal
_MODEL = None; _TOKENIZER = None; _LOAD_ERR = None

def _load():
    global _MODEL, _TOKENIZER, _LOAD_ERR
    if _MODEL is not None or _LOAD_ERR is not None: return
    try:
        from transformers import AutoModelForSeq2SeqLM, AutoTokenizer
        model_id = os.environ.get("MODEL_ID", "t5-small")
        _TOKENIZER = AutoTokenizer.from_pretrained(model_id)
        _MODEL = AutoModelForSeq2SeqLM.from_pretrained(model_id)
    except Exception as e:
        _LOAD_ERR = e

def _gen(prompt: str, max_new_tokens: int = 64) -> str:
    inputs = _TOKENIZER(prompt, return_tensors="pt", truncation=True)
    outputs = _MODEL.generate(**inputs, max_new_tokens=max_new_tokens)
    return _TOKENIZER.decode(outputs[0], skip_special_tokens=True)

Intent = Literal["summarize", "paraphrase", "title"]

def get_llm_response(message: str, language: str = "en", intent: Intent = "summarize") -> str:
    _load()
    if _LOAD_ERR or _MODEL is None:
        tag = (language or "en").upper()
        return f"[{tag} assistant] (fallback) {message[:120]}"
    text = message.strip()
    if intent == "paraphrase":
        out = _gen(f"paraphrase: {text}", 72)
        return out or _gen(f"summarize: {text}", 64)
    if intent == "title":
        out = _gen(f"summarize: {text}", 32)
        return out if len(out) <= 80 else out[:77] + "..."
    return _gen(f"summarize: {text}", 72)
