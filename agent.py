import json, os
import ollama
from dotenv import load_dotenv
from google import genai
from google.genai import types
from posthog import Posthog
import time
from datahub.ingestion.graph.client import DataHubGraph, DatahubClientConfig
from datahub.metadata.schema_classes import (
    DatasetPropertiesClass, GlobalTagsClass, OwnershipClass, SchemaMetadataClass)

load_dotenv()

graph = DataHubGraph(DatahubClientConfig(server="http://localhost:8080"))

def load_catalog():
    out = []
    for urn in graph.get_urns_by_filter(entity_types=["dataset"]):
        p = graph.get_aspect(urn, DatasetPropertiesClass)
        t = graph.get_aspect(urn, GlobalTagsClass)
        o = graph.get_aspect(urn, OwnershipClass)
        s = graph.get_aspect(urn, SchemaMetadataClass)
        out.append({
            "name": p.name if p else None,
            "description": p.description if p else None,
            "url": p.externalUrl if p else None,
            "properties": p.customProperties if p else {},
            "tags": [x.tag.split("urn:li:tag:")[-1] for x in t.tags] if t else [],
            "owners": [x.owner.split("urn:li:corpuser:")[-1] for x in o.owners] if o else [],
            "columns": [{"name": f.fieldPath, "type": f.nativeDataType,
                         "description": f.description} for f in s.fields] if s else [],
        })
    return out

CATALOG = load_catalog()

RUN_ID = time.strftime("%Y%m%d-%H%M")

def search_catalog(query: str) -> list:
    """Search datasets by keyword in name, title, description, tags, owner or columns."""
    q = query.lower()
    return [d for d in CATALOG if q in json.dumps(d).lower()]

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
ph = Posthog(os.getenv("POSTHOG_API_KEY"), host=os.getenv("POSTHOG_HOST"))

def log(model, question, answer, latency, correct=None, tokens=None):
    ph.capture(distinct_id="foroozan", event="catalog_query",
               properties={"model": model, "question": question, "run_id": RUN_ID,
                           "answer": answer, "latency_s": round(latency, 2),
                           "answer_len": len(answer or ""), "correct": correct,
                           "tokens": tokens})

def ask(question: str) -> str:
    r = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=question,
        config=types.GenerateContentConfig(tools=[search_catalog]),
    )
    return r.text, (r.usage_metadata.total_token_count if r.usage_metadata else 0)

def ask_qwen(question: str):
    msgs = [{"role": "system", "content": "Always call search_catalog with one short keyword (e.g. 'sentiment') before answering. Answer only from its results."},
            {"role": "user", "content": question}]
    r = ollama.chat(model="qwen2.5:1.5b", messages=msgs, tools=[search_catalog], options={"temperature": 0})
    tokens = (r.prompt_eval_count or 0) + (r.eval_count or 0)
    if r.message.tool_calls:
        msgs.append(r.message)
        for call in r.message.tool_calls:
            args = call.function.arguments or {}
            q = args.get("query") or next(iter(args.values()), "")
            if isinstance(q, list):
                q = q[0] if q else ""
            result = search_catalog(str(q))
            msgs.append({"role": "tool", "content": json.dumps(result), "tool_name": call.function.name})
        r = ollama.chat(model="qwen2.5:1.5b", messages=msgs, options={"temperature": 0})
        tokens += (r.prompt_eval_count or 0) + (r.eval_count or 0)
    return r.message.content, tokens

if __name__ == "__main__":
    questions = json.load(open("questions.json", encoding="utf-8"))
    for name, fn in [("gemini-3.5-flash-lite", ask), ("qwen2.5:1.5b", ask_qwen)]:
        score = 0
        for item in questions:
            t = time.time()
            a, tok = fn(item["question"])
            a = a or ""
            correct = all(k.lower() in a.lower().replace(",", "") for k in item["expected"]) if item["expected"] else None
            score += bool(correct)
            log(name, item["question"], a, time.time() - t, correct, tok)
            print(f"[{name}] Q{item['id']} correct={correct}")
            if name.startswith("gemini"):
                time.sleep(10)  # stay under 15 requests/min
        print(f"{name}: {score}/19 auto-graded correct\n")
    ph.shutdown()