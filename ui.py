import sys
from api import get_available_sports, get_leagues, get_league_matches, get_live_matches, get_today_matches
from analysis import analyze_match


def show_header():
    print('\n=== WETT-PREDICTIONS BOT ===')
    print('CLI-Dashboard, Live-Ticker und sportartspezifische Match-Analyse.')


def show_dashboard():
    live_matches = get_live_matches()
    today_matches = get_today_matches()
    sports = get_available_sports()

    print('\n--- Dashboard ---')
    print(f'Verfügbare Sportarten: {len(sports)}')
    print(f'Live-Spiele: {len(live_matches)}')
    print(f'Spiele heute: {len(today_matches)}')
    if live_matches:
        print('\nAktuelle Live-Spiele:')
        for match in live_matches[:5]:
            home = match['homeTeam']['name']
            away = match['awayTeam']['name']
            score = match['score']['fullTime']
            print(f' - {home} {score.get("home", 0)}:{score.get("away", 0)} {away}')


def show_sports_overview():
    sports = get_available_sports()
    print('\n--- Verfügbare Sportarten ---')
    for sport in sports:
        print(f' - {sport["name"]}')

    if len(sports) == 1 and sports[0]['id'] == 'football':
        print('\n--- Fußball-Ligen ---')
        leagues = get_leagues(sports[0]['id'])
        for league in leagues[:20]:
            print(f' - {league["name"]} ({league["area"]})')
        print(f'... insgesamt {len(leagues)} Ligen')


def choose_sport():
    sports = get_available_sports()
    print('\n--- Sportarten ---')
    for i, sport in enumerate(sports, start=1):
        print(f'{i}. {sport["name"]}')
    selection = input('\nWähle eine Sportart (Nummer): ').strip()
    try:
        idx = int(selection) - 1
        return sports[idx]
    except (ValueError, IndexError):
        print('Ungültige Auswahl. Bitte erneut versuchen.')
        return choose_sport()


def choose_league(sport_id='football'):
    leagues = get_leagues(sport_id)
    if not leagues:
        print('Keine Ligen gefunden.')
        return None

    print('\n--- Ligen ---')
    for i, league in enumerate(leagues, start=1):
        print(f'{i}. {league["name"]} ({league["area"]})')
    selection = input('\nWähle eine Liga (Nummer): ').strip()
    try:
        idx = int(selection) - 1
        return leagues[idx]
    except (ValueError, IndexError):
        print('Ungültige Auswahl. Bitte erneut versuchen.')
        return choose_league(sport_id)


def choose_match(league_id, sport_id='football'):
    if league_id is None:
        return None

    matches = get_league_matches(league_id, sport_id)
    if not matches:
        print('Keine Spiele für diese Liga gefunden.')
        return None

    # Filter nur aktive/geplante Spiele
    active_statuses = ['NS', 'TBD', '1H', 'HT', '2H', 'ET', 'P', 'LIVE', 'FT', 'AET', 'PEN']
    active_matches = [m for m in matches if m.get('status') in active_statuses]

    if not active_matches:
        print('Keine aktiven/geplanten Spiele für diese Liga gefunden.')
        return None

    print(f'\\n--- Spiele ({len(active_matches)} aktive) ---')
    for i, match in enumerate(active_matches, start=1):
        home = match['homeTeam']['name']
        away = match['awayTeam']['name']
        time = match['utcDate']
        status = match['status']
        score = match['score']['fullTime']
        score_str = f' {score.get("home", 0)}:{score.get("away", 0)}' if status not in ['NS', 'TBD'] else ''
        print(f'{i}. {home} vs {away}{score_str} ({status}) - {time}')
    selection = input('\\nWähle ein Spiel (Nummer): ').strip()
    try:
        idx = int(selection) - 1
        return active_matches[idx]
    except (ValueError, IndexError):
        print('Ungültige Auswahl. Bitte erneut versuchen.')
        return choose_match(league_id, sport_id)


def show_match_detail(match, sport_id='football'):
    if not match:
        print('Kein Spiel ausgewählt.')
        return

    home = match['homeTeam']['name']
    away = match['awayTeam']['name']
    competition = match.get('competition', 'Liga')
    status = match.get('status')
    score = match['score']['fullTime']
    fixture_status = match.get('raw', {}).get('fixture', {}).get('status', {}).get('short', '-')

    print('\n=== SPIELDETAILS ===')
    print(f'Liga: {competition}')
    print(f'Match: {home} vs. {away}')
    print(f'Status: {status} ({fixture_status})')
    print(f'Score: {score.get("home", 0)}:{score.get("away", 0)}')

    recommendation = analyze_match(match, sport_id)
    print('\n=== PROGNOSE / EMPFEHLUNG ===')
    print(f'Empfehlung: {recommendation.title}')
    print(recommendation.summary)
    if recommendation.details:
        print(recommendation.details)
    if recommendation.value:
        print('\n! Value-Bet erkannt – prüfe Einsatz und Live-Daten sorgfältig !')


def main_menu():
    show_header()
    show_dashboard()

    while True:
        print('\nMenü:')
        print('1. Sportarten & Ligen anzeigen')
        print('2. Sportart und Spiel wählen')
        print('3. Aktualisieren')
        print('4. Beenden')
        choice = input('Wähle eine Option: ').strip()

        if choice == '1':
            show_sports_overview()
        elif choice == '2':
            sport = choose_sport()
            print(f'Gewählte Sportart: {sport["name"]}')
            league = choose_league(sport['id'])
            if league:
                match = choose_match(league['id'], sport['id'])
                if match:
                    show_match_detail(match, sport['id'])
        elif choice == '3':
            show_dashboard()
        elif choice == '4':
            print('Beende den Bot. Viel Erfolg!')
            sys.exit(0)
        else:
            print('Ungültige Option.')
