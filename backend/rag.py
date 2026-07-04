"""Retrieval-Augmented Q&A over policy documents with citations.

Retrieval is a lightweight TF overlap score (no embedding service needed for the
prototype; swap in Vertex AI Search / pgvector for production). Answers are
grounded: if nothing relevant is retrieved, it refuses rather than hallucinating.
"""
import re

import ai
from database import query

_WORD = re.compile(r"[a-z0-9]+")


def _tokens(text):
    return _WORD.findall(text.lower())


def _score(q_tokens, doc_tokens):
    doc_set = {}
    for t in doc_tokens:
        doc_set[t] = doc_set.get(t, 0) + 1
    return sum(doc_set.get(t, 0) for t in q_tokens if len(t) > 3)


def retrieve(question, k=2):
    docs = query("SELECT id, title, content, source FROM documents")
    qt = _tokens(question)
    scored = [(d, _score(qt, _tokens(d["content"] + " " + d["title"]))) for d in docs]
    scored.sort(key=lambda x: x[1], reverse=True)
    return [d for d, s in scored[:k] if s > 0]


def ask(question):
    hits = retrieve(question)
    if not hits:
        return {
            "answer": "I don't have any policy documents covering that. Try asking about waste, "
                      "air quality, water supply, or grievance handling.",
            "citations": [],
            "source": "rules",
        }
    context = "\n\n".join(f"[{i+1}] {d['title']} ({d['source']}):\n{d['content']}"
                          for i, d in enumerate(hits))
    citations = [{"n": i + 1, "title": d["title"], "source": d["source"]}
                 for i, d in enumerate(hits)]

    prompt = (
        f"Answer the question using ONLY the sources below. Cite sources inline as [1], [2]. "
        f"If the sources don't answer it, say so.\n\nSOURCES:\n{context}\n\nQUESTION: {question}"
    )
    answer = ai.generate(prompt, temperature=0.2)
    if not answer:
        # Offline fallback: return the most relevant sentence(s).
        best = hits[0]
        sents = re.split(r"(?<=[.]) ", best["content"])
        qt = set(_tokens(question))
        ranked = sorted(sents, key=lambda s: len(qt & set(_tokens(s))), reverse=True)
        snippet = " ".join(ranked[:2])
        answer = f"{snippet} [1]"
    return {"answer": answer, "citations": citations, "source": ai.enabled() and "gemini" or "rules"}
