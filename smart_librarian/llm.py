# llm.py  (Chat Completions version)
from typing import List, Dict, Any
from openai import OpenAI
from smart_librarian.tools import get_summary_by_title

SYSTEM = (
    "Ești Smart Librarian. Primești candidați de la RAG și recomanzi 1 titlu. "
    "După recomandare, APELEAZĂ tool-ul get_summary_by_title pentru titlul ales "
    "și include rezumatul complet în răspunsul final (RO)."
)

TOOLS = [{
    "type": "function",
    "function": {
        "name": "get_summary_by_title",
        "description": "Return full book summary for an exact title",
        "parameters": {
            "type": "object",
            "properties": {"title": {"type": "string"}},
            "required": ["title"]
        }
    }
}]

def recommend_with_tool(user_query: str, candidates: List[Dict[str, Any]]) -> str:
    client = OpenAI()

    context = "Candidați din RAG:\n" + "\n".join(
        f"- {c['metadata']['title']}: {c['document']}" for c in candidates
    )

    messages = [
        {"role": "system", "content": SYSTEM},
        {"role": "user", "content": user_query + "\n\n" + context}
    ]

    # 1) Ask the model; allow it to call tools
    first = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=messages,
        tools=TOOLS,
        tool_choice="auto",
        temperature=0.2,
    )

    msg = first.choices[0].message
    tool_calls = msg.tool_calls or []

    if not tool_calls:
        # No tool call; just return the text
        return msg.content or "(fără conținut)"

    # 2) Execute tool calls locally
    messages.append({"role": "assistant", "content": msg.content or "", "tool_calls": [
        {
            "id": tc.id,
            "type": "function",
            "function": {"name": tc.function.name, "arguments": tc.function.arguments}
        } for tc in tool_calls
    ]})

    for tc in tool_calls:
        if tc.function.name == "get_summary_by_title":
            import json
            args = json.loads(tc.function.arguments or "{}")
            title = args.get("title", "")
            try:
                summary = get_summary_by_title(title)
            except Exception as e:
                summary = f"Eroare: {e}"
            # Provide the tool result
            messages.append({
                "role": "tool",
                "tool_call_id": tc.id,
                "name": "get_summary_by_title",
                "content": summary,
            })

    # 3) Ask the model to produce the final combined answer
    final = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=messages,
        temperature=0.2,
    )
    return final.choices[0].message.content or "(fără conținut)"



