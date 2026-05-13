from typing import Dict, Any
from models import Recommendation
from api import get_match_events, get_match_statistics, get_match_player_statistics, get_top_scorers, get_team_squad

LIVE_STATUSES = {'1H', '2H', 'HT', 'ET', 'P', 'LIVE', 'TBD', 'FT', 'AET', 'PEN'}
SCHEDULED_STATUSES = {'NS', 'TBD'}


def analyze_match(match: Dict[str, Any], sport_id: str = 'football') -> Recommendation:
    if sport_id == 'football':
        return _analyze_football(match)
    if sport_id == 'basketball':
        return _analyze_basketball(match)
    return _analyze_default(match)


def _analyze_football(match: Dict[str, Any]) -> Recommendation:
    score = match.get('score', {})
    status = match.get('status', 'UNKNOWN')
    home = match.get('homeTeam', {}).get('name', 'Heim')
    away = match.get('awayTeam', {}).get('name', 'Gast')

    home_goals = score.get('fullTime', {}).get('home', 0) or 0
    away_goals = score.get('fullTime', {}).get('away', 0) or 0
    total_goals = home_goals + away_goals
    minute_info = _extract_minute(match)

    if status in LIVE_STATUSES:
        prediction = _football_live_prediction(match, home, away, home_goals, away_goals, total_goals, minute_info)
        return Recommendation(
            title='Fußball Live-Analyse',
            summary=prediction['summary'],
            details=prediction['details'],
            value=prediction['value'],
        )

    if status in SCHEDULED_STATUSES:
        prediction = _football_pre_match_prediction(home, away)
        return Recommendation(
            title='Fußball Vor-Spiel Analyse',
            summary=prediction['summary'],
            details=prediction['details'],
            value=prediction['value'],
        )

    return Recommendation(
        title='Fußball-Analyse',
        summary=f'{home} vs. {away} ({status})',
        details='Zu diesem Spiel sind aktuell keine spezifischen Empfehlungen verfügbar.',
        value=False,
    )


def _football_live_prediction(match, home, away, home_goals, away_goals, total_goals, minute_info):
    match_id = match.get('id')
    favorite = _detect_favorite(match, home, away, home_goals, away_goals)
    winner = _detect_winner(home, away, home_goals, away_goals)
    over_under = _detect_over_under(total_goals)

    # Echte Daten holen
    events = get_match_events(match_id) if match_id else []
    stats = get_match_statistics(match_id) if match_id else []
    player_stats = get_match_player_statistics(match_id) if match_id else []

    top_player = _guess_top_player_from_data(player_stats, favorite, home, away)
    next_goal_team = _predict_next_goal(events, home, away, home_goals, away_goals)
    combo = _build_combo_bet_from_data(winner, over_under, next_goal_team)
    value = _detect_value_bet_from_data(home_goals, away_goals, total_goals, stats, events)

    summary = f'{winner} ist aktuell der wahrscheinlichere Sieger basierend auf Live-Daten.'
    details = (
        'Ergebnisse im Block (mit echten API-Daten):\n'
        f' - Spielstand: {home_goals}:{away_goals}\n'
        f' - Favorit: {favorite}\n'
        f' - Über/Unter: {over_under}\n'
        f' - Empfohlener Topspieler / Torschütze: {top_player}\n'
        f' - Nächstes Tor wahrscheinlich: {next_goal_team}\n'
        f' - Kombi-Wette: {combo}\n'
        f' - Live-Minute: {minute_info}\n'
        f' - Events bisher: {len(events)} (Tore, Karten, Wechsel)\n'
        '\nHinweis: Diese Analyse nutzt echte Live-Events, Spielerstatistiken und Match-Daten für präzisere Vorhersagen.'
    )
    return {'summary': summary, 'details': details, 'value': value}


def _football_pre_match_prediction(home, away):
    """Erweiterte Vor-Spiel-Analyse mit Wahrscheinlichkeitsberechnung"""
    try:
        # Versuche Team-IDs und Liga-Info aus dem Match zu extrahieren
        # Für echte Wahrscheinlichkeiten brauchen wir historische Daten
        match_id = None  # Würde aus dem Match kommen
        league_id = None  # Würde aus dem Match kommen
        season = 2023  # Aktuelle Saison

        # Simulierte Team-Statistiken (in echt würden wir get_team_statistics() verwenden)
        home_stats = _get_simulated_team_stats(home, 'home')
        away_stats = _get_simulated_team_stats(away, 'away')

        # Wahrscheinlichkeitsberechnung
        probabilities = _calculate_match_probabilities(home_stats, away_stats)

        # Favorit bestimmen
        favorite = home if probabilities['home_win'] > probabilities['away_win'] else away
        if abs(probabilities['home_win'] - probabilities['away_win']) < 0.1:
            favorite = f"{home} oder {away} (ausgeglichen)"

        # Über/Unter basierend auf erwarteten Toren
        expected_goals = (home_stats['avg_goals_scored'] + away_stats['avg_goals_conceded']) / 2
        over_under = 'Über 2.5 Tore' if expected_goals > 1.3 else 'Unter 2.5 Tore'

        # Topspieler-Vorhersage basierend auf Team-Stats
        top_player = _predict_top_player_from_team_stats(home_stats, away_stats, home, away)

        # Kombi-Wette
        combo = _build_pre_match_combo(probabilities, over_under)

        # Value-Bet-Erkennung
        value = _detect_pre_match_value_bet(probabilities, home_stats, away_stats)

        summary = f'{home} gegen {away} – Wahrscheinlichkeitsanalyse vor Anpfiff.'
        details = (
            'Ergebnisse im Block (Vor-Spiel-Analyse mit Wahrscheinlichkeiten):\n'
            f' - Favorit: {favorite}\n'
            f' - Wahrscheinlichkeiten: {home} {probabilities["home_win"]:.1%} | X {probabilities["draw"]:.1%} | {away} {probabilities["away_win"]:.1%}\n'
            f' - Über/Unter-Empfehlung: {over_under} (erwartete Tore: {expected_goals:.1f})\n'
            f' - Empfohlener Topspieler / Torschütze: {top_player}\n'
            f' - Kombi-Wette: {combo}\n'
            f' - Team-Form: {home} ({home_stats["form_points"]}/15 Pkt) vs. {away} ({away_stats["form_points"]}/15 Pkt)\n'
            '\nHinweis: Diese Analyse basiert auf simulierten Team-Statistiken. In Produktion würden echte historische '
            'Daten von der API verwendet werden für maximale Präzision.'
        )

        return {'summary': summary, 'details': details, 'value': value}

    except Exception as e:
        # Fallback auf einfache Analyse
        return _fallback_pre_match_prediction(home, away, str(e))


def _detect_winner(home, away, home_goals, away_goals):
    if home_goals > away_goals:
        return home
    if away_goals > home_goals:
        return away
    return 'Unentschieden möglich'


def _detect_favorite(match, home, away, home_goals, away_goals):
    if home_goals > away_goals:
        return home
    if away_goals > home_goals:
        return away
    if match.get('raw', {}).get('teams', {}).get('home', {}).get('winner'):
        return home
    if match.get('raw', {}).get('teams', {}).get('away', {}).get('winner'):
        return away
    return home


def _detect_over_under(total_goals):
    if total_goals >= 3:
        return 'Über 2.5 Tore'
    if total_goals == 2:
        return 'Über/Unter 2.5 Tore (knapp)'
    return 'Unter 2.5 Tore'


def _guess_top_player_from_data(player_stats, favorite, home, away):
    """Nutzt echte Spielerstatistiken für Topspieler-Vorhersage"""
    if not player_stats:
        return f'Torschütze vom Favoriten ({favorite})'

    # Sammle Spieler mit den meisten Schüssen/Torschüssen
    top_players = []
    for team_data in player_stats:
        team_name = team_data.get('team', {}).get('name', '')
        players = team_data.get('players', [])
        for player in players:
            stats = player.get('statistics', [{}])[0]
            shots = stats.get('shots', {}).get('total', 0)
            shots_on = stats.get('shots', {}).get('on', 0)
            goals = stats.get('goals', {}).get('total', 0)
            if shots > 0 or goals > 0:
                top_players.append({
                    'name': player.get('player', {}).get('name', 'Unbekannt'),
                    'team': team_name,
                    'shots': shots,
                    'shots_on': shots_on,
                    'goals': goals,
                    'score': goals * 3 + shots_on * 2 + shots  # Gewichtete Punktzahl
                })

    if top_players:
        # Sortiere nach Score und nimm die Top 2
        top_players.sort(key=lambda x: x['score'], reverse=True)
        top_2 = top_players[:2]
        names = [p['name'] for p in top_2]
        return f'{", ".join(names)} (basierend auf Schüssen: {[p["shots"] for p in top_2]})'

    return f'Torschütze vom Favoriten ({favorite})'


def _predict_next_goal(events, home, away, home_goals, away_goals):
    """Analysiert Events um das nächste Tor vorherzusagen"""
    if not events:
        return f'{home} oder {away} (keine Events verfügbar)'

    # Zähle Events pro Team
    home_events = sum(1 for e in events if e.get('team', {}).get('name') == home)
    away_events = sum(1 for e in events if e.get('team', {}).get('name') == away)

    # Zähle gefährliche Events (Schüsse, Chancen)
    home_dangerous = sum(1 for e in events if e.get('team', {}).get('name') == home and
                        e.get('type') in ['Shot', 'Goal', 'subst', 'Card'])
    away_dangerous = sum(1 for e in events if e.get('team', {}).get('name') == away and
                        e.get('type') in ['Shot', 'Goal', 'subst', 'Card'])

    if home_dangerous > away_dangerous:
        return f'{home} (mehr gefährliche Aktionen: {home_dangerous} vs {away_dangerous})'
    elif away_dangerous > home_dangerous:
        return f'{away} (mehr gefährliche Aktionen: {away_dangerous} vs {home_dangerous})'
    else:
        return f'{home} oder {away} (ausgeglichen)'


def _build_combo_bet_from_data(winner, over_under, next_goal_team):
    """Erstellt Kombi-Wette basierend auf echten Daten"""
    if winner == 'Unentschieden möglich':
        return f'Beide Teams treffen + {over_under}'
    return f'Sieg {winner} + {over_under} + nächstes Tor {next_goal_team}'


def _detect_value_bet_from_data(home_goals, away_goals, total_goals, stats, events):
    """Erkennt Value-Bets basierend auf echten Statistiken"""
    # Basis-Heuristik
    base_value = abs(home_goals - away_goals) >= 2 or total_goals >= 3

    # Zusätzliche Analyse der Stats
    if stats:
        for team_stats in stats:
            statistics = team_stats.get('statistics', {})
            # Wenn ein Team deutlich mehr Ballbesitz hat (>70%)
            ball_possession = statistics.get('Ball Possession', '0%')
            if '%' in ball_possession:
                possession = int(ball_possession.strip('%'))
                if possession > 70:
                    base_value = True
                    break

    # Events-Analyse
    if events:
        # Wenn viele Karten, könnte es turbulent werden
        cards = sum(1 for e in events if e.get('type') == 'Card')
        if cards >= 4:
            base_value = True

    return base_value


def _get_simulated_team_stats(team_name, position):
    """Simuliert Team-Statistiken basierend auf Team-Namen und Position"""
    # In Produktion würden wir echte API-Daten verwenden
    # Hier simulieren wir basierend auf Team-Namen-Mustern

    base_stats = {
        'avg_goals_scored': 1.5,
        'avg_goals_conceded': 1.2,
        'win_rate': 0.4,
        'draw_rate': 0.25,
        'loss_rate': 0.35,
        'form_points': 8,  # Punkte aus letzten 5 Spielen (3 pro Sieg)
        'home_advantage': 1.2 if position == 'home' else 1.0,
        'clean_sheets': 0.3,
        'over_2_5_rate': 0.5,
    }

    # Anpassungen basierend auf Team-Namen (simulierte Stärke)
    name_lower = team_name.lower()

    # Starke Teams (basierend auf bekannten Namen)
    strong_teams = ['bayern', 'real madrid', 'barcelona', 'manchester', 'liverpool', 'chelsea', 'juventus', 'psg']
    if any(strong in name_lower for strong in strong_teams):
        base_stats.update({
            'avg_goals_scored': 2.2,
            'win_rate': 0.55,
            'form_points': 12,
        })

    # Schwache Teams
    weak_teams = ['absteiger', 'aufsteiger', 'united']  # united könnte schwach sein
    if any(weak in name_lower for weak in weak_teams):
        base_stats.update({
            'avg_goals_scored': 1.0,
            'win_rate': 0.25,
            'form_points': 5,
        })

    return base_stats


def _calculate_match_probabilities(home_stats, away_stats):
    """Berechnet Wahrscheinlichkeiten für Sieg, Unentschieden, Niederlage"""

    # Basis-Wahrscheinlichkeiten aus Team-Statistiken
    home_strength = (home_stats['win_rate'] * 0.7 + home_stats['avg_goals_scored'] * 0.2 +
                    home_stats['form_points'] / 15 * 0.1) * home_stats['home_advantage']

    away_strength = (away_stats['win_rate'] * 0.7 + away_stats['avg_goals_scored'] * 0.2 +
                    away_stats['form_points'] / 15 * 0.1)

    # Normalisiere Stärken
    total_strength = home_strength + away_strength
    if total_strength == 0:
        home_strength = away_strength = 0.5
    else:
        home_strength = home_strength / total_strength
        away_strength = away_strength / total_strength

    # Wahrscheinlichkeiten berechnen (Poisson-Verteilung ähnlich)
    # Sieg-Wahrscheinlichkeiten
    home_win_prob = home_strength * 0.6 + 0.2  # Heimvorteil + Basis
    away_win_prob = away_strength * 0.5 + 0.15

    # Unentschieden-Wahrscheinlichkeit
    draw_prob = 0.25 + (abs(home_strength - away_strength) * -0.1)  # Weniger Unentschieden bei ungleichen Teams

    # Normalisiere auf 100%
    total = home_win_prob + draw_prob + away_win_prob
    home_win_prob /= total
    draw_prob /= total
    away_win_prob /= total

    return {
        'home_win': home_win_prob,
        'draw': draw_prob,
        'away_win': away_win_prob,
    }


def _predict_top_player_from_team_stats(home_stats, away_stats, home_team, away_team):
    """Sagt Topspieler basierend auf Team-Statistiken voraus"""
    home_scoring = home_stats['avg_goals_scored'] * home_stats['win_rate']
    away_scoring = away_stats['avg_goals_scored'] * away_stats['win_rate']

    if home_scoring > away_scoring * 1.2:
        return f'Stürmer von {home_team} (stärkste Offensive)'
    elif away_scoring > home_scoring * 1.2:
        return f'Stürmer von {away_team} (stärkste Offensive)'
    else:
        return f'Stürmer von {home_team} oder {away_team} (ausgeglichene Offensiven)'


def _build_pre_match_combo(probabilities, over_under):
    """Erstellt Kombi-Wette für Vor-Spiel-Analyse"""
    if probabilities['home_win'] > 0.45:
        return f'Heimsieg + {over_under}'
    elif probabilities['away_win'] > 0.35:
        return f'Auswärtssieg + {over_under}'
    else:
        return f'Beide Teams treffen + {over_under}'


def _detect_pre_match_value_bet(probabilities, home_stats, away_stats):
    """Erkennt Value-Bets vor dem Spiel"""
    # Value-Bet wenn:
    # - Ein Team deutlich favorisiert ist (>60% Wahrscheinlichkeit)
    # - Aber die Quote wahrscheinlich höher ist als die Wahrscheinlichkeit
    # - Oder wenn Form-Diskrepanz besteht

    max_prob = max(probabilities.values())
    form_diff = abs(home_stats['form_points'] - away_stats['form_points'])

    return max_prob > 0.6 or form_diff >= 8


def _fallback_pre_match_prediction(home, away, error_msg):
    """Fallback für einfache Vor-Spiel-Analyse"""
    return {
        'summary': f'{home} gegen {away} – Grundlegende Analyse.',
        'details': (
            'Ergebnisse im Block (Fallback-Analyse):\n'
            f' - Favorit: {home} (Heimvorteil)\n'
            f' - Über/Unter-Empfehlung: Über 2.5 Tore\n'
            f' - Empfohlener Topspieler: Stürmer von {home}\n'
            f' - Kombi-Wette: Sieg {home} + Über 2.5 Tore\n'
            f'\nHinweis: Erweiterte Analyse nicht verfügbar ({error_msg}). '
            'Verwendet einfache Heuristiken.'
        ),
        'value': False
    }


def _analyze_default(match: Dict[str, Any]) -> Recommendation:
    home = match.get('homeTeam', {}).get('name', 'Heim')
    away = match.get('awayTeam', {}).get('name', 'Gast')
    status = match.get('status', 'UNKNOWN')
    return Recommendation(
        title='Allgemeine Match-Analyse',
        summary=f'{home} vs. {away} ({status})',
        details='Sportartspezifische Analyse ist für diesen Typ noch nicht implementiert.',
        value=False,
    )


def _extract_minute(match: Dict[str, Any]) -> str:
    raw_status = match.get('raw', {}).get('fixture', {}).get('status', {})
    elapsed = raw_status.get('elapsed')
    if elapsed:
        return f'{elapsed}’ Minute'
    return 'Live' if match.get('status') in LIVE_STATUSES else 'Geplant'


def _live_recommendation(home, away, home_goals, away_goals, total_goals, minute_info) -> Recommendation:
    goal_diff = home_goals - away_goals
    if home_goals > away_goals:
        winner = home
        under_over = 'Über 1.5 Tore' if total_goals >= 2 else 'Unter 2.5 Tore'
        title = 'Live-Favorit: Heimteam'
        summary = f'{winner} führt aktuell {home_goals}:{away_goals} ({minute_info}).'
        details = (
            f'Live-Empfehlung: {winner} ist im Vorteil. {under_over}. '
            f'Empfohlener Tipp: Sieg {winner} oder nächstes Tor {winner}.'
        )
        value = abs(goal_diff) >= 2 or total_goals >= 3
    elif away_goals > home_goals:
        winner = away
        under_over = 'Über 1.5 Tore' if total_goals >= 2 else 'Unter 2.5 Tore'
        title = 'Live-Favorit: Auswärtsteam'
        summary = f'{winner} führt aktuell {home_goals}:{away_goals} ({minute_info}).'
        details = (
            f'Live-Empfehlung: {winner} hält die Führung. {under_over}. '
            f'Empfohlener Tipp: Sieg {winner} oder nächstes Tor {winner}.'
        )
        value = abs(goal_diff) >= 2 or total_goals >= 3
    else:
        title = 'Live-Spiel offen'
        summary = f'Aktuell steht es {home_goals}:{away_goals} ({minute_info}).'
        next_goal_tip = f'Als nächste Wette eignet sich: nächstes Tor von {home} oder {away}.'
        details = (
            'Live-Empfehlung: Das Spiel ist ausgeglichen. Beobachte Pressing, Ballbesitz und Torchancen. '
            f'{next_goal_tip} Bei vielen Chancen kann auch Über 1.5 Tore sinnvoll sein.'
        )
        value = total_goals >= 2

    return Recommendation(title=title, summary=summary, details=details, value=value)


def _pre_match_recommendation(home, away) -> Recommendation:
    title = 'Vor-Spiel-Wett-Empfehlung'
    summary = f'{home} gegen {away} – Analyse vor dem Anpfiff.'
    details = (
        'Vor dem Spiel empfehlen wir eine klassische Analyse der Form, Heimstärke und letzten Ergebnisse. '
        'Nutze diese CLI, um Live-Daten beim Spielstart erneut zu prüfen. '
        'Bei Fußball sind Über/Unter, Doppelte Chance und Torwetten gute Startpunkte.'
    )
    if home == away:
        details = 'Das Spiel wirkt ungewöhnlich; bitte prüfe die letzten Daten und Team-Aufstellungen.'
    return Recommendation(title=title, summary=summary, details=details, value=False)
