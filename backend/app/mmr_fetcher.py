import os
import requests

TRN_KEY = os.getenv('TRN_API_KEY')
TRN_BASE = 'https://public-api.tracker.gg/v2/rocket-league/standard/profile'

# This module contains helper functions to fetch MMR data from Tracker Network.
# IMPORTANT: Call this from a backend service — do NOT expose TRN_KEY to clients.


def fetch_trn_profile(platform: str, platform_id: str) -> dict:
    if not TRN_KEY:
        raise RuntimeError("TRN_API_KEY not configured in environment")
    url = f"{TRN_BASE}/{platform}/{platform_id}"
    headers = {
        'TRN-Api-Key': TRN_KEY,
        'Accept': 'application/json',
        'User-Agent': 'RLMastery/0.1'
    }
    r = requests.get(url, headers=headers, timeout=10)
    r.raise_for_status()
    return r.json()


def extract_mmr_from_trn(data: dict) -> dict:
    # Parse typical tracker.gg response. This may vary; inspect payload during development.
    mmr = {}
    for seg in data.get('data', {}).get('segments', []):
        name = seg.get('metadata', {}).get('name', '').lower()
        stats = seg.get('stats', {})
        rating = stats.get('rating', {})
        value = rating.get('value')
        if 'duel' in name or '1v1' in name:
            mmr['DUEL'] = value
        elif 'doubles' in name or '2v2' in name:
            mmr['DOUBLES'] = value
        elif 'standard' in name or '3v3' in name:
            mmr['STANDARD'] = value
    return mmr
