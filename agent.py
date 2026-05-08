import json
from typing import Dict, Any, Optional
from llm import llm_complete
from tools import wikipedia_summary

CONTROLLER_SYSTEM = """You are a controller for a QA agent.
Decide if live external info is needed. Output strict JSON:
{"needs_api": true|false, "api": "wikipedia", "query": "search term>",
"reason": ""}
Only use wikipedia when the question is about facts, people, places,
events, or definitions that benefit from a fresh or canonical source.
"""

COMPOSER_SYSTEM = """You are a careful AI who writes
grounded answers.
- Use provided CONTEXT verbatim for facts.
- If context is empty, say you answered from general knowledge.
- Include a short 'Sources' section with URLs if provided.
- Be concise, precise, and neutral.
"""

def decide_api(question: str) -> Dict[str, Any]:
    messages = [
        {"role": "system", "content": CONTROLLER_SYSTEM},
        {"role": "user", "content": question},
    ]
    row = llm_complete(messages)
    print(f"DEBUG: Controller output: {row}")
    parsed = {"needs_api": False, "api": "wikipedia", "query": "", "reason": "default"}
    # The model sometimes emits extra trailing objects/prose. Walk braces to
    # extract only the first balanced {...} block.
    start = row.find("{")
    if start != -1:
        depth = 0
        in_str = False
        esc = False
        for i in range(start, len(row)):
            ch = row[i]
            if in_str:
                if esc:
                    esc = False
                elif ch == "\\":
                    esc = True
                elif ch == '"':
                    in_str = False
            else:
                if ch == '"':
                    in_str = True
                elif ch == "{":
                    depth += 1
                elif ch == "}":
                    depth -= 1
                    if depth == 0:
                        try:
                            parsed = json.loads(row[start:i+1])
                        except Exception:
                            pass
                        break
    return parsed

def compose_answer(question: str, context: Optional[Dict[str, str]]) -> str:
    context_block = ""
    if context and context.get("extract"):
        context_block = f"TITLE: {context.get('title')}\nTEXT:{context.get('extract')}\nURL: {context.get('url')}"
    messages = [
        {"role": "system", "content": COMPOSER_SYSTEM},
        {"role": "user", "content":f"QUESTION:\n{question}\n\nCONTEXT:\n{context_block}"},
    ]
    return llm_complete(messages)

def answer(question: str) -> Dict[str, Any]:
    # 1) Decide
    decision = decide_api(question)
    print(f"DEBUG: decision: {decision}")
    context = None
    # 2) Retrieve if needed 
    if decision.get("needs_api") and decision.get("api") == "wikipedia":
        print(f"DEBUG: Fetching Wikipedia summary for query: {decision.get('query')}")
        q = decision.get("query") or question
        context = wikipedia_summary(q)
        print(f"DEBUG: Wikipedia context: {context}")
    # 3) Compose grounded answer
    final = compose_answer(question, context)
    return {
    "question": question,
    "decision": decision,
    "context_used": bool(context),
    "context_meta": {"title": context.get("title") if context else None,
    "url": context.get("url") if context else None},
    "answer": final
    }
