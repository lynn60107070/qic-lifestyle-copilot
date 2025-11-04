from typing import List, Dict
import numpy as np
from fastembed import TextEmbedding
from qdrant_client.http import models as rest
from .config import TOP_K, FRONT_CARDS, EPSILON
from .scenarios import generate as gen_scenarios

EMB = TextEmbedding()

class EpsGreedy:
    def __init__(self, n=10, eps=EPSILON):
        self.eps, self.n = eps, n
        self.counts = np.zeros(n); self.values = np.zeros(n)
    def select(self):
        return np.random.randint(self.n) if np.random.rand()<self.eps else int(np.argmax(self.values))
    def update(self, i, r):
        self.counts[i]+=1; self.values[i]+= (r - self.values[i]) / self.counts[i]

def _embed(text: str):
    return list(EMB.embed([text]))[0]

def candidate_gen(client, collection, user, now_ctx="evening", area=None, k=TOP_K):
    q = f"{'family' if user.get('has_family') else ''} {'vehicle' if user.get('has_vehicle') else ''} {user.get('work_area','')} {now_ctx} convenient"
    vec = _embed(q)
    flt = None
    if area: flt = rest.Filter(must=[rest.FieldCondition(key="area", match=rest.MatchText(text=area))])
    hits = client.search(collection, query_vector=vec, limit=k, query_filter=flt)
    return hits

def rerank(hits, user):
    scored = []
    for h in hits:
        p = h.payload; score = float(h.score)
        if user.get("has_family") and str(p.get("family_friendly")).lower()=="true": score += 0.2
        if user.get("work_area")==p.get("area"): score += 0.1
        if "renewal" in (p.get("tags") or "") and user.get("has_vehicle"): score += 0.15
        scored.append((score, p))
    scored.sort(key=lambda x:x[0], reverse=True)
    return [p for _,p in scored]

def to_cards(items: List[Dict], user: Dict, area: str) -> List[Dict]:
    cards = []
    # 1) Model-driven items
    for p in items[:FRONT_CARDS]:
        because = []
        if str(p.get("family_friendly")).lower()=="true": because.append("family-friendly")
        because.append(f"near {p.get('area')}")
        if "renewal" in (p.get("tags") or ""): because.append("vehicle renewal helper")
        cards.append({
            "id": p.get("id"), "title": f"{p.get('name')} — {p.get('category').title()}",
            "category": p.get("category"), "detail": p.get("desc"),
            "because": because, "loyalty_points": 25, "cta": "1-tap",
            "action": "book" if p.get("category") in ["clinic","event"] else ("renew" if p.get("category")=="garage" else "navigate"),
            "payload": p
        })
    # 2) Proactive scenarios (prepend)
    scns = gen_scenarios(user, area)
    for s in scns[::-1]:
        cards.insert(0, {
            "id": s["id"], "title": s["title"], "category": "scenario",
            "detail": s["detail"], "because": s["why"], "loyalty_points": s["loyalty_points"],
            "cta":"1-tap", "action": s["action"], "payload": {}
        })
    return cards[:max(FRONT_CARDS, len(scns)+FRONT_CARDS)]
