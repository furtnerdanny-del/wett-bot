import os
from datetime import datetime
import requests
from cache import get_cached_data, save_to_cache

FOOTBALL_API_KEY = os.getenv('FOOTBALL_API_KEY', 'adf1fbf98e70271b780b9e0490363e42')
BASE_URL = 'https://v3.football.api-sports.io/'

HEADERS = {
    'x-apisports-key': FOOTBALL_API_KEY,
    'Accept': 'application/json',
}


class ApiError(Exception):
    pass


def fetch_json(endpoint, params=None):
    params = params or {}
    cache_key = endpoint + '?' + '&'.join(f'{k}={v}' for k, v in sorted(params.items())) if params else endpoint
    cached = get_cached_data(cache_key)
    if cached is not None:
        return cached

    url = BASE_URL + endpoint
    response = requests.get(url, headers=HEADERS, params=params, timeout=20)
    if response.status_code == 200:
        data = response.json()
        if data.get('errors'):
            raise ApiError(f'API error: {data["errors"]}')
        save_to_cache(cache_key, data)
        return data

    raise ApiError(f'API error {response.status_code}: {response.text}')


def get_available_sports():
    try:
        data = fetch_json('sports')
        response = data.get('response', [])
        sports = []
        seen = set()
        for item in response:
            sport = item.get('sport', item)
            name = sport.get('name') or sport.get('key')
            if name and name.lower() not in seen:
                seen.add(name.lower())
                sports.append({'id': name.lower(), 'name': name})
        if sports:
            return sports
    except ApiError:
        pass

    return [
        {'id': 'football', 'name': 'Fußball'},
    ]


def _normalize_match(item):
    fixture = item.get('fixture', {})
    teams = item.get('teams', {})
    goals = item.get('goals', {})
    score = item.get('score', {})

    return {
        'id': fixture.get('id'),
        'competition': item.get('league', {}).get('name', 'Liga'),
        'area': item.get('league', {}).get('country', 'International'),
        'status': fixture.get('status', {}).get('short') or fixture.get('status', {}).get('long') or 'UNKNOWN',
        'utcDate': fixture.get('date'),
        'homeTeam': {'name': teams.get('home', {}).get('name', 'Heim')},
        'awayTeam': {'name': teams.get('away', {}).get('name', 'Gast')},
        'score': {
            'fullTime': {
                'home': goals.get('home') or 0,
                'away': goals.get('away') or 0,
            },
            'halfTime': {
                'home': score.get('halfTime', {}).get('home') or 0,
                'away': score.get('halfTime', {}).get('away') or 0,
            },
        },
        'raw': item,
    }


def get_leagues(sport_id='football'):
    # API-Football unterstützt derzeit nur Fußball,
    # aber die Signatur ermöglicht später weitere Sportarten.
    # Free-Plan: nur 2022-2024 verfügbar, verwende 2023 als Standard
    current_year = datetime.utcnow().year
    available_seasons = [2022, 2023, 2024]  # Free-Plan Limits
    season = current_year if current_year in available_seasons else 2023
    
    params = {'season': season}
    try:
        data = fetch_json('leagues', params=params)
        items = data.get('response', [])
        leagues = {}
        for item in items:
            league = item.get('league', {})
            country = item.get('country', {})
            if not league:
                continue
            league_id = league.get('id')
            if league_id in leagues:
                continue
            leagues[league_id] = {
                'id': league_id,
                'name': league.get('name', 'Liga'),
                'area': country.get('name', 'International'),
                'type': league.get('type', 'UNKNOWN'),
            }
        return sorted(leagues.values(), key=lambda item: item['name'])
    except ApiError as e:
        print(f"API-Fehler bei Ligen-Abfrage: {e}")
        # Fallback: Leere Liste statt Abbruch
        return []


def get_league_matches(competition_id, sport_id='football'):
    # Free-Plan: nur 2022-2024 verfügbar
    available_seasons = [2022, 2023, 2024]
    current_year = datetime.utcnow().year
    season = current_year if current_year in available_seasons else 2023
    
    params = {'league': competition_id, 'season': season}
    try:
        data = fetch_json('fixtures', params=params)
        return [_normalize_match(item) for item in data.get('response', [])]
    except ApiError as e:
        print(f"API-Fehler bei Liga-Spielen: {e}")
        return []


def get_live_matches(sport_id='football'):
    data = fetch_json('fixtures', params={'live': 'all'})
    return [_normalize_match(item) for item in data.get('response', [])]


def get_today_matches(sport_id='football'):
    today = datetime.utcnow().date().isoformat()
    params = {'date': today}
    data = fetch_json('fixtures', params=params)
    return [_normalize_match(item) for item in data.get('response', [])]


def get_match_events(match_id, sport_id='football'):
    data = fetch_json('fixtures/events', params={'fixture': match_id})
    return data.get('response', [])


def get_match_lineups(match_id, sport_id='football'):
    data = fetch_json('fixtures/lineups', params={'fixture': match_id})
    return data.get('response', [])


def get_match_statistics(match_id, sport_id='football'):
    data = fetch_json('fixtures/statistics', params={'fixture': match_id})
    return data.get('response', [])


def get_match_player_statistics(match_id, sport_id='football'):
    data = fetch_json('fixtures/players', params={'fixture': match_id})
    return data.get('response', [])


def get_team_statistics(team_id, league_id, season, sport_id='football'):
    params = {'team': team_id, 'league': league_id, 'season': season}
    data = fetch_json('teams/statistics', params=params)
    return data.get('response', {})


def get_player_statistics(player_id, season, sport_id='football'):
    params = {'id': player_id, 'season': season}
    data = fetch_json('players', params=params)
    return data.get('response', [])


def get_top_scorers(league_id, season, sport_id='football'):
    params = {'league': league_id, 'season': season}
    data = fetch_json('players/topscorers', params=params)
    return data.get('response', [])


def get_team_squad(team_id, season, sport_id='football'):
    params = {'team': team_id, 'season': season}
    data = fetch_json('players/squads', params=params)
    return data.get('response', [])
