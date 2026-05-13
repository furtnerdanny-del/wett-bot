# wett-bot

Ein Python-basiertes Wett-Predictions-Tool mit CLI-Dashboard, Live-Ticker und Match-Analyse.

## Was das Projekt kann

- Live-Spiele abrufen
- Tages-Spiele anzeigen
- Wettbewerbe / Ligen auflisten
- Spielanalyse mit Wett-Empfehlungen
- Cache für API-Antworten (SQLite)
- **ECHTE DATEN**: Nutzt Live-Events, Spielerstatistiken, Match-Stats für präzisere Vorhersagen

## Dateien

- `cache.py` — SQLite-Caching für API-Abfragen
- `api.py` — API-Football-Wrapper mit echten Daten (Events, Statistiken, Spieler)
- `models.py` — Datamodelle für Sport, Liga, Spiel und Empfehlung
- `analysis.py` — Empfehlungen und Live-Analyse
- `ui.py` — CLI-Menü und Dashboard
- `main.py` — Startpunkt
- `requirements.txt` — benötigte Python-Pakete

## Nutzung

1. Python-Umgebung vorbereiten:
   ```bash
   python3 -m pip install -r requirements.txt
   ```
2. API-Key als Umgebungsvariable setzen:
   ```bash
   export FOOTBALL_API_KEY=adf1fbf98e70271b780b9e0490363e42
   ```
3. Bot starten:
   ```bash
   python3 main.py
   ```

## Hinweis

- Der Bot verwendet nun API-Football (`https://v3.football.api-sports.io/`).
- Aktuell steht Fußball im Fokus. Die CLI zeigt verfügbare Sportarten und die abgerufenen Ligen.
- Die Analyse ist jetzt sportartspezifisch strukturiert: Fußball erhält eigene Live- und Vor-Spiel-Logik, andere Sportarten können später eigene Regeln bekommen.
- **ECHTE DATEN**: Der Bot nutzt jetzt echte API-Daten wie Live-Events, Spielerstatistiken und Match-Statistiken für präzisere Vorhersagen anstatt nur einfacher Heuristiken.
- Die Analyse nutzt jetzt Live-Daten und liefert eine klarere Empfehlung für Live- und Vor-Spiel-Situationen.
