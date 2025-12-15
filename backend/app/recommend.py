from typing import List, Dict, Any
from .models import TrainingPack, TrainingPackTag, Tag
from sqlalchemy.orm import Session

# Very small recommendation engine: filter by tag and suggested_rank proximity
RANKS = ['Bronze','Silver','Gold','Platinum','Diamond','Champion','GrandChampion']


def rank_index(rank: str) -> int:
    try:
        return RANKS.index(rank)
    except Exception:
        return -1


def rank_proximity_score(user_rank: str, pack_rank: str) -> float:
    ui = rank_index(user_rank)
    pi = rank_index(pack_rank)
    if ui < 0 or pi < 0:
        return 0.5
    d = abs(ui - pi)
    if d == 0:
        return 1.0
    if d == 1:
        return 0.6
    return 0.2


def recommend_packs(db: Session, user_rank: str, diagnostic_tag: str, n: int = 3) -> List[Dict[str, Any]]:
    # Simple approach: find packs that have tag matching diagnostic_tag (case-insensitive)
    # Query packs that have the tag
    tag = db.query(Tag).filter(Tag.name.ilike(diagnostic_tag)).first()
    candidates = []
    if tag:
        rows = (db.query(TrainingPack)
                .join(TrainingPackTag, TrainingPack.id == TrainingPackTag.pack_id)
                .filter(TrainingPackTag.tag_id == tag.id)
                .all())
        for p in rows:
            score = 3.0 + rank_proximity_score(user_rank, p.suggested_rank or '')
            candidates.append((score, p))

    # If not enough candidates, add packs by rank proximity
    if len(candidates) < n:
        packs = db.query(TrainingPack).all()
        for p in packs:
            score = rank_proximity_score(user_rank, p.suggested_rank or '')
            candidates.append((score, p))

    candidates.sort(key=lambda x: x[0], reverse=True)
    result = []
    seen = set()
    for score, p in candidates:
        if p.id in seen:
            continue
        seen.add(p.id)
        result.append({
            'pack': {
                'id': p.id,
                'pack_code': p.pack_code,
                'name': p.name,
                'creator': p.creator,
                'suggested_rank': p.suggested_rank,
                'xp_reward': p.xp_reward
            },
            'score': score
        })
        if len(result) >= n:
            break
    return result
