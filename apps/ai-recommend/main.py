from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Optional
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity
import random

app = FastAPI(title="SmartCart AI Recommendations")

PRODUCTS = [
    {"id":f"prod_{i}","name":n,"category":c,"price":p,"tags":t}
    for i,(n,c,p,t) in enumerate([
        ("iPhone 15 Pro","electronics",89999,["phone","apple","mobile"]),
        ("Samsung Galaxy S24","electronics",74999,["phone","samsung","mobile"]),
        ("Nike Air Max","footwear",8999,["shoes","sports","nike"]),
        ("Adidas Ultraboost","footwear",12999,["shoes","sports","adidas"]),
        ("Clean Code Book","books",599,["books","technical","coding"]),
        ("The Pragmatic Programmer","books",799,["books","technical","coding"]),
        ("Sony WH-1000XM5","electronics",24999,["audio","wireless","electronics"]),
        ("Yoga Mat 6mm","fitness",1299,["yoga","fitness","sports"]),
        ("Coffee Maker Deluxe","appliances",3499,["kitchen","coffee","appliances"]),
        ("Laptop Stand","accessories",1899,["laptop","desk","work"]),
    ])
]
ALL_TAGS = list(set(tag for p in PRODUCTS for tag in p["tags"]))
def vec(prod): return [1 if t in prod["tags"] else 0 for t in ALL_TAGS]
MATRIX = np.array([vec(p) for p in PRODUCTS])

class RecommendRequest(BaseModel):
    user_id: str
    viewed_product_ids: List[str] = []
    cart_product_ids: List[str] = []
    limit: Optional[int] = 5

@app.get("/health")
def health(): return {"status":"UP","service":"ai-recommend"}

@app.post("/api/recommendations")
def recommend(req: RecommendRequest):
    if req.limit < 1 or req.limit > 20:
        raise HTTPException(400, "limit must be between 1 and 20")
    seen = set(req.viewed_product_ids + req.cart_product_ids)
    candidates = [p for p in PRODUCTS if p["id"] not in seen]
    if not seen:
        recs = random.sample(candidates, min(req.limit, len(candidates)))
        return {"recommendations":recs,"strategy":"cold_start","user_id":req.user_id}
    sidxs = [i for i,p in enumerate(PRODUCTS) if p["id"] in seen]
    profile = np.mean(MATRIX[sidxs],axis=0).reshape(1,-1)
    cidxs = [i for i,p in enumerate(PRODUCTS) if p["id"] not in seen]
    if not cidxs:
        return {"recommendations":[],"strategy":"no_candidates","user_id":req.user_id}
    scores = cosine_similarity(profile,MATRIX[cidxs])[0]
    top = np.argsort(scores)[::-1][:req.limit]
    return {"recommendations":[PRODUCTS[cidxs[i]] for i in top],"strategy":"content_based","user_id":req.user_id}

@app.get("/api/recommendations/explain/{product_id}")
def explain(product_id: str):
    prod = next((p for p in PRODUCTS if p["id"]==product_id), None)
    if not prod: raise HTTPException(404,"Product not found")
    idx = next(i for i,p in enumerate(PRODUCTS) if p["id"]==product_id)
    scores = cosine_similarity(MATRIX[idx].reshape(1,-1),MATRIX)[0]
    similar = [(PRODUCTS[i]["name"],float(scores[i])) for i in np.argsort(scores)[::-1][1:4]]
    return {"product":prod["name"],"similar":similar,"based_on":"tag_overlap"}
