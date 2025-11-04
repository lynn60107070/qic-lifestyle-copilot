from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import pandas as pd
from .data_loader import load_providers
from .models import RecommendRequest, ActionRequest
from .recs import candidate_gen, rerank, to_cards, EpsGreedy
from .metrics import timed, log_click, snapshot
from .state import USERS, add_points
from .config import FRONT_CARDS

app = FastAPI(title="QIC Lifestyle Co-Pilot")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_credentials=True,
                   allow_methods=["*"], allow_headers=["*"])

client, collection, providers_df = load_providers()
bandit = EpsGreedy(n=max(5, FRONT_CARDS), eps=0.15)

@app.get("/health")
def health(): return {"ok": True}

@app.get("/config")
def config(): return {"front_cards": FRONT_CARDS}

@timed
@app.post("/recommend")
def recommend(req: RecommendRequest):
    user = USERS.get(req.user_id)
    if not user: raise HTTPException(404, "Unknown user")
    hits = candidate_gen(client, collection, user, now_ctx="evening", area=req.context_area)
    reranked = rerank(hits, user)
    cards = to_cards(reranked, user, req.context_area or user.get("work_area",""))
    # bandit slotting swap
    if cards:
        i = bandit.select() % len(cards); cards[0], cards[i] = cards[i], cards[0]
    return {"cards": cards, "loyalty_points": user["loyalty_points"]}

@app.post("/action/book")
def action_book(req: ActionRequest):
    log_click(req.card_id, reward=1.0)
    add_points(req.user_id, 25, "booking")
    return {"status":"ok","message":"Booked successfully","loyalty_awarded":25}

@app.post("/action/renew")
def action_renew(req: ActionRequest):
    log_click(req.card_id, reward=1.0)
    add_points(req.user_id, 25, "renewal")
    return {"status":"ok","message":"Vehicle renewal prepared","loyalty_awarded":25}

@app.get("/metrics")
def metrics(): return snapshot()

from .state import USERS, LOYALTY_LEDGER

@app.get("/loyalty/{user_id}")
def loyalty(user_id: str):
    u = USERS.get(user_id)
    if not u: 
        raise HTTPException(404, "Unknown user")
    return {
        "user_id": user_id,
        "loyalty_points": int(u["loyalty_points"]),
        "recent": LOYALTY_LEDGER.get(user_id, [])[-5:]
    }

