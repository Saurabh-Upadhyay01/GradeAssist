import json
import re
from typing import Dict, Any, Optional
from langchain_groq import ChatGroq
from langchain_core.messages import SystemMessage, HumanMessage
from backend.config import GROQ_API_KEY, DEFAULT_GROQ_MODEL

def clean_json_response(raw_text: str) -> str:
    text = raw_text.strip()
    if text.startswith("```"):
        text = re.sub(r"^```(?:json)?\s*", "", text, flags=re.IGNORECASE)
        text = re.sub(r"\s*```$", "", text)
    
    first_brace = text.find("{")
    last_brace = text.rfind("}")
    if first_brace != -1 and last_brace != -1 and last_brace > first_brace:
        return text[first_brace:last_brace + 1]
    return text

def get_chat_model(api_key: Optional[str] = None, model_name: Optional[str] = None, temperature: float = 0.1) -> Optional[ChatGroq]:
    key = (api_key or GROQ_API_KEY or "").strip()
    if not key:
        return None
    model = (model_name or DEFAULT_GROQ_MODEL or "openai/gpt-oss-120b").strip()
    return ChatGroq(
        groq_api_key=key,
        model_name=model,
        temperature=temperature,
        max_retries=2,
        request_timeout=60
    )

def invoke_llm_json(
    system_prompt: str,
    user_prompt: str,
    api_key: Optional[str] = None,
    model_name: Optional[str] = None,
    temperature: float = 0.1
) -> Dict[str, Any]:
    target_model = model_name or DEFAULT_GROQ_MODEL or "openai/gpt-oss-120b"
    model = get_chat_model(api_key=api_key, model_name=target_model, temperature=temperature)
    if not model:
        raise ValueError("Groq API key is missing. Please provide a valid GROQ_API_KEY or use Demo Mode.")

    messages = [
        SystemMessage(content=system_prompt),
        HumanMessage(content=user_prompt)
    ]

    try:
        response = model.invoke(messages)
        cleaned = clean_json_response(response.content)
        return json.loads(cleaned)
    except Exception as initial_err:
        # If the requested model is not found (404), fallback to active available model
        err_str = str(initial_err)
        if "model_not_found" in err_str or "404" in err_str:
            fallback_models = ["openai/gpt-oss-120b", "qwen/qwen3.8-27b", "openai/gpt-oss-20b"]
            for fb in fallback_models:
                if fb != target_model:
                    try:
                        fb_model = get_chat_model(api_key=api_key, model_name=fb, temperature=temperature)
                        res = fb_model.invoke(messages)
                        return json.loads(clean_json_response(res.content))
                    except Exception:
                        continue
        
        # If JSONDecodeError, try to repair
        if "JSONDecodeError" in err_str or isinstance(initial_err, json.JSONDecodeError):
            try:
                repair_prompt = f"The following text was supposed to be pure JSON but had a syntax error. Fix it and output ONLY valid JSON:\n\n{response.content}"
                repair_res = model.invoke([HumanMessage(content=repair_prompt)])
                return json.loads(clean_json_response(repair_res.content))
            except Exception:
                pass

        raise RuntimeError(f"Groq LLM invocation error: {str(initial_err)}")
