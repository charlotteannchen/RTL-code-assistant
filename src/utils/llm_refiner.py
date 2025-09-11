"""
LLM Refiner - Uses an LLM to refine RTL code (Verilog/VHDL)
Given a natural language description, generated code, and analyzer issues,
returns an improved version of the code and a concise change summary.

Requires OPENAI_API_KEY in environment.
"""

from typing import Dict, Optional
import os

# Support both OpenAI SDK v1.x (OpenAI client) and legacy v0.x (openai module)
USE_NEW_CLIENT = False
OpenAIClient = None  # type: ignore
openai_legacy = None  # type: ignore

try:  # Try new SDK first
	from openai import OpenAI as _OpenAI
	OpenAIClient = _OpenAI  # type: ignore
	USE_NEW_CLIENT = True
except Exception:  # Fallback to legacy
	try:
		import openai as _openai_legacy  # type: ignore
		openai_legacy = _openai_legacy
		USE_NEW_CLIENT = False
	except Exception:
		OpenAIClient = None
		openai_legacy = None


DEFAULT_SYSTEM_PROMPT = (
	"You are an expert RTL design assistant. You fix Verilog/VHDL code based on a description and a list of static analysis issues. "
	"Goals: (1) Correct functional/syntax issues, (2) Follow best practices (non-blocking in sequential, explicit resets), "
	"(3) Keep module interface stable unless obviously wrong, (4) Keep code simple and readable, (5) Preserve comments. "
	"Return ONLY the final corrected code."
)


class LLMRefiner:
	"""Refines RTL code with an LLM given description, code, and issues."""

	def __init__(self, model: str = "gpt-4o-mini", system_prompt: str = DEFAULT_SYSTEM_PROMPT):
		self.model = model
		self.system_prompt = system_prompt
		self._client = None

	def _get_client(self):
		"""Return an OpenAI client (new SDK) or configured legacy module."""
		if self._client is not None:
			return self._client
		api_key = os.getenv("OPENAI_API_KEY")
		if not api_key:
			raise RuntimeError("OPENAI_API_KEY is not set in environment")
		if USE_NEW_CLIENT and OpenAIClient is not None:
			self._client = OpenAIClient(api_key=api_key)
			return self._client
		if openai_legacy is not None:
			openai_legacy.api_key = api_key
			self._client = openai_legacy
			return self._client
		raise RuntimeError("OpenAI SDK not available. Please install 'openai' package.")

	def refine(self, description: str, language: str, code: str, issues_text: str) -> str:
		"""Call the LLM to refine the code and return the improved version as a string."""
		client = self._get_client()

		user_prompt = (
			f"Description:\n{description}\n\n"
			f"Language: {language}\n\n"
			"Static analysis issues (may be noisy, fix only real problems):\n"
			f"{issues_text}\n\n"
			"Please provide the corrected code below (return only code, no explanations):\n"
		)

		# Use Chat Completions (new SDK) or ChatCompletion (legacy)
		if USE_NEW_CLIENT and hasattr(client, "chat"):
			resp = client.chat.completions.create(
				model=self.model,
				messages=[
					{"role": "system", "content": self.system_prompt},
					{"role": "user", "content": user_prompt},
					{"role": "user", "content": code},
				],
				temperature=0.2,
			)
			return (resp.choices[0].message.content or "").strip()
		# Legacy openai
		if hasattr(client, "ChatCompletion"):
			resp = client.ChatCompletion.create(
				model=self.model,
				messages=[
					{"role": "system", "content": self.system_prompt},
					{"role": "user", "content": user_prompt},
					{"role": "user", "content": code},
				],
				temperature=0.2,
			)
			content = resp["choices"][0]["message"]["content"]
			return (content or "").strip()
		return code
