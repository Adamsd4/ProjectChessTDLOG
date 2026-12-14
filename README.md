# Révision d'ouverture d'échecs

Notre projet est une application basée sur le fonctionnement d'[Anki](fr.wikipedia.org/wiki/Anki) permettant aux utilisateurs **de mémoriser des ouvertures d'échecs.**

<ins>Planning prévisionnel:</ins>

7/12 : anki, avoir fini échiquier, début d'interface (échiquier) \
14/12 : Transcription échiquier en PGN/FEN, stockage d'ouvertures \
21/12 : Création et révision des ouvertures fonctionnelles, menu rudimentaire, passage sur l'environnement uv pour faciliter les tests  \
04/01/27 : Gérer la modification des répertoires / améliorer la création avec l'API lichess \
11/01/27 : Finir l'interface graphique \
15/01/27 : TRANSPARENTS \
18/01/27 : SOUTENANCE

## Installation et lancement

Le projet utilise [uv](https://docs.astral.sh/uv/).

```
uv sync               # crée l'environnement .venv et installe les dépendances
uv run python main.py # lance l'application
```

## Tests

```
uv run pytest
uv run pytest --cov=engine --cov=training --cov=openings --cov-report=term-missing
```