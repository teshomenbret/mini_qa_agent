import os
import httpx
from dotenv import load_dotenv

from typing import List, Dict, Any

load_dotenv()

class LLMError(Exception):
	pass

def _ollama_complete(messages: List[Dict[str, str]], model: str = "gemma3:1b") -> str:
	url = "http://localhost:11434/api/chat"
	payload = {"model": model, "messages": messages, "stream": False}
	with httpx.Client(timeout=60) as client:
		r = client.post(url, json=payload)
		r.raise_for_status()
		return r.json()["message"]["content"].strip()

def _openai_complete(messages: List[Dict[str, str]], model: str = "gpt-4o-mini") -> str:
	api_key = os.getenv("OPENAI_API_KEY")
	if not api_key:
		raise LLMError("Missing OPENAI_API_KEY")
	url = "https://api.openai.com/v1/chat/completions"
	payload = {"model": model, "messages": messages, "temperature": 0.2}
	headers = {"Authorization": f"Bearer {api_key}"}
	with httpx.Client(timeout=60) as client:
		r = client.post(url, json=payload, headers=headers)
		if r.status_code >= 400:
			raise LLMError(f"OpenAI {r.status_code}: {r.text}")
		return r.json()["choices"][0]["message"]["content"].strip()

def llm_complete(messages: List[Dict[str, str]], model: str = None) -> str:
	provider = os.getenv("LLM_PROVIDER", "ollama").lower()
	print(f"DEBUG: LLM_PROVIDER={provider}")
	if provider == "openai":
		print("DEBUG: Using OpenAI API for completion")
		return _openai_complete(messages, model=model or "gpt-4o-mini")
	return _ollama_complete(messages, model=model or "gemma3:1b")
