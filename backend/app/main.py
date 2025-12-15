from fastapi import FastAPI, Depends, HTTPException, status
from sqlalchemy.orm import Session
from . import database, models, schemas, mmr_fetcher, recommend
from fastapi.middleware.cors import CORSMiddleware
import os

app = FastAPI(title='RL Mastery Backend - Dev')

app.add_middleware(
    CORSMiddleware,
    allow_origins=[os.getenv('FRONTEND_URL', 'http://localhost:5173')],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Dependency
def get_db():
    db = database.SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.on_event('startup')
def on_startup():
    database.create_tables()
    # Optionally seed some training packs if none exist
    db = database.SessionLocal()
    try:
        count = db.query(models.TrainingPack).count()
        if count == 0:
            seed_packs = [
                {'pack_code':'8989-AAAA-BBBB-CCCC','name':'Diamond Aerials by Poquito','creator':'Poquito','suggested_rank':'Diamond','xp_reward':60},
                {'pack_code':'6CE4-7D20-7BD5-C800','name':'Advanced Aerials','creator':'Wayprotein','suggested_rank':'Platinum','xp_reward':50},
                {'pack_code':'0A7E-C7C8-DE7C-28CA','name':'Wall Shots Mastery','creator':'Wayprotein','suggested_rank':'Diamond','xp_reward':55},
                {'pack_code':'1111-2222-3333-4444','name':'Basic Goalie Drills','creator':'Coach','suggested_rank':'Gold','xp_reward':40},
                {'pack_code':'7777-8888-9999-0000','name':'Dribbling Essentials','creator':'Trainer','suggested_rank':'Silver','xp_reward':35}
            ]
            for p in seed_packs:
                tp = models.TrainingPack(**p)
                db.add(tp)
            db.commit()
    finally:
        db.close()

@app.get('/health')
def health():
    return {'status':'ok'}

@app.post('/auth/register', response_model=schemas.UserOut)
def register(u: schemas.UserCreate, db: Session = Depends(get_db)):
    # Simple register (no password hashing here — replace in prod)
    if db.query(models.User).filter(models.User.username == u.username).first():
        raise HTTPException(status_code=400, detail='username exists')
    user = models.User(username=u.username, email=u.email)
    db.add(user)
    db.commit()
    db.refresh(user)
    return user

@app.post('/profile/link')
def link_profile(p: schemas.PlatformLinkIn, db: Session = Depends(get_db)):
    # For demo: create platform link and attempt immediate mmr fetch via TRN
    user = db.query(models.User).first()  # demo: pick first user — integrate auth in prod
    if not user:
        raise HTTPException(status_code=404, detail='no users present; create one first via /auth/register')
    pl = models.PlatformLink(user_id=user.id, platform_type=p.platform_type.upper(), platform_id=p.platform_id, display_name=p.display_name)
    db.add(pl)
    db.commit()
    db.refresh(pl)
    # Attempt to fetch mmr (non-blocking in prod)
    try:
        data = mmr_fetcher.fetch_trn_profile(p.platform_type, p.platform_id)
        mmr = mmr_fetcher.extract_mmr_from_trn(data)
        for k, v in mmr.items():
            # write to mmr_history
            mh = models.MMRHistory(user_id=user.id, platform_link_id=pl.id, playlist=k, mmr=v, mmr_raw={'raw': data})
            db.add(mh)
        db.commit()
    except Exception as e:
        # Return link info and note that fetching failed (likely due to TRN key or 404)
        return {'platform_link': {'id': pl.id, 'platform_type': pl.platform_type, 'platform_id': pl.platform_id}, 'fetch_error': str(e)}
    return {'platform_link': {'id': pl.id, 'platform_type': pl.platform_type, 'platform_id': pl.platform_id}, 'mmr': mmr}

@app.post('/mmr/fetch')
def mmr_fetch(inp: schemas.MMRFetchIn, db: Session = Depends(get_db)):
    pl = db.query(models.PlatformLink).filter(models.PlatformLink.id == inp.platform_link_id).first()
    if not pl:
        raise HTTPException(status_code=404, detail='platform link not found')
    try:
        data = mmr_fetcher.fetch_trn_profile(pl.platform_type.lower(), pl.platform_id)
        mmr = mmr_fetcher.extract_mmr_from_trn(data)
        for k, v in mmr.items():
            mh = models.MMRHistory(user_id=pl.user_id, platform_link_id=pl.id, playlist=k, mmr=v, mmr_raw={'raw': data})
            db.add(mh)
        db.commit()
        return {'mmr': mmr}
    except Exception as e:
        raise HTTPException(status_code=502, detail=str(e))

@app.post('/recommendations')
def recs(inp: schemas.RecommendationIn, db: Session = Depends(get_db)):
    # get user's latest mmr for playlist
    mh = (db.query(models.MMRHistory)
          .filter(models.MMRHistory.user_id == inp.user_id, models.MMRHistory.playlist == inp.playlist)
          .order_by(models.MMRHistory.fetched_at.desc())
          .first())
    if not mh:
        raise HTTPException(status_code=404, detail='no mmr data for this playlist; run mmr fetch')
    # convert mmr to rank simplified
    mmr = mh.mmr
    user_rank = convert_mmr_to_rank(mmr)
    recs = recommend.recommend_packs(db, user_rank, inp.diagnostic_tag, n=3)
    return {'recommendations': recs}

# small helper

def convert_mmr_to_rank(mmr: int) -> str:
    if mmr is None:
        return 'Gold'
    if mmr >= 1201:
        return 'GrandChampion'
    if mmr >= 1001:
        return 'Champion'
    if mmr >= 801:
        return 'Diamond'
    if mmr >= 601:
        return 'Platinum'
    if mmr >= 401:
        return 'Gold'
    if mmr >= 201:
        return 'Silver'
    return 'Bronze'
