# CLI

Ten projekt ma proste komendy CLI uruchamiane jako moduły Pythona. Wszystkie
przykłady odpalaj z katalogu głównego projektu.

## Przygotowanie środowiska

Utwórz i aktywuj wirtualne środowisko:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Zainstaluj zależności:

```bash
pip install -r requirements.txt
```

Ustaw zmienne środowiskowe w pliku `.env`. Konfiguracja jest ładowana przez
`python-dotenv`, więc komendy same przeczytają ten plik.

Minimalna konfiguracja dla lokalnej bazy MySQL z `compose.yaml`:

```dotenv
DB_USER=marketrics
DB_PASSWORD=marketrics
DB_HOST=127.0.0.1
DB_PORT=3320
DB_NAME=marketrics

DOLT_HOST=127.0.0.1
DOLT_PORT=3308
DOLT_USER=root
DOLT_PASSWORD=
DOLT_CONNECT_TIMEOUT=10
DOLT_READ_TIMEOUT=60
DOLT_WRITE_TIMEOUT=60
```

Uruchom MySQL:

```bash
docker compose up -d mysql
```

Komendy `dolt_import` potrzebują też osobnego serwera Dolt SQL. Najprościej
uruchomić go komendą pomocniczą:

```bash
PYTHONPATH=src .venv/bin/python -m marketrics.cli.dolt_repo serve --repository earnings
```

Ta komenda:

- klonuje repozytorium, jeżeli nie istnieje lokalnie,
- wykonuje `dolt pull`, jeżeli repozytorium już istnieje,
- ustawia lokalną tożsamość Dolt dla repozytorium,
- uruchamia `dolt sql-server` na hoście i porcie z `.env`.

Ten proces musi zostać uruchomiony w osobnym terminalu i działać podczas importu.
Jeżeli port lub host są inne, dopasuj `DOLT_HOST` i `DOLT_PORT` w `.env`.
Domyślna tożsamość Dolt to `Marketrics Importer <marketrics@example.local>`.
Możesz ją nadpisać zmiennymi `DOLT_USER_NAME` i `DOLT_USER_EMAIL`.

Wgraj migracje:

```bash
PYTHONPATH=src .venv/bin/alembic upgrade head
```

## Wzorzec uruchamiania

Komendy są w katalogu `src/marketrics/cli`, dlatego przy lokalnym uruchamianiu
trzeba ustawić `PYTHONPATH=src`.

Ogólny schemat:

```bash
PYTHONPATH=src .venv/bin/python -m marketrics.cli.NAZWA_MODULU OPCJE
```

Jeżeli aktywowałeś `.venv`, możesz skrócić komendę:

```bash
PYTHONPATH=src python -m marketrics.cli.NAZWA_MODULU OPCJE
```

## Import podstawowych danych instrumentu

Aktualizuje podstawowe dane instrumentu, np. nazwę, sektor lub inne dane
zwracane przez skonfigurowanego providera.

```bash
PYTHONPATH=src .venv/bin/python -m marketrics.cli.basic_data_import --ticker AAPL
```

Krótsza wersja opcji:

```bash
PYTHONPATH=src .venv/bin/python -m marketrics.cli.basic_data_import -t AAPL
```

Instrument musi już istnieć w bazie. Jeżeli go nie ma, komenda wypisze:

```text
Cannot find instrument AAPL
```

## Import cen instrumentu

Pobiera dane cenowe dla instrumentu z bazy.

```bash
PYTHONPATH=src .venv/bin/python -m marketrics.cli.price_data_import --ticker AAPL
```

Krótsza wersja opcji:

```bash
PYTHONPATH=src .venv/bin/python -m marketrics.cli.price_data_import -t AAPL
```

Tak samo jak przy danych podstawowych, ticker musi istnieć w bazie.

## Import danych z Dolt

Moduł `dolt_import` ma grupę podkomend. Obecnie skonfigurowane repozytorium to:

```text
earnings
```

Przed importem uruchom Dolt SQL Server w osobnym terminalu:

```bash
PYTHONPATH=src .venv/bin/python -m marketrics.cli.dolt_repo serve --repository earnings
```

### Synchronizacja zmian

Synchronizacja pobiera zmiany od ostatnio zapamiętanego commita Dolt.

```bash
PYTHONPATH=src .venv/bin/python -m marketrics.cli.dolt_import sync --repository earnings
```

Jeżeli baza jest aktualna, zobaczysz komunikat w stylu:

```text
Repository 'earnings' is up to date at <commit>.
```

### Backfill pełnej historii

Backfill importuje pełne dane dla skonfigurowanych instrumentów.

```bash
PYTHONPATH=src .venv/bin/python -m marketrics.cli.dolt_import backfill --repository earnings
```

Możesz ograniczyć import do jednego tickera:

```bash
PYTHONPATH=src .venv/bin/python -m marketrics.cli.dolt_import backfill --repository earnings --ticker AAPL
```

Krótsza wersja opcji:

```bash
PYTHONPATH=src .venv/bin/python -m marketrics.cli.dolt_import backfill --repository earnings -t AAPL
```

## Liczenie wskaźników

Komenda `indicator_calculate` liczy wskaźniki dla jednego instrumentu i zapisuje
wyniki do tabeli `indicator_result`.

```bash
PYTHONPATH=src .venv/bin/python -m marketrics.cli.indicator_calculate --ticker AAPL --date 2026-06-29
```

Krótsza wersja opcji:

```bash
PYTHONPATH=src .venv/bin/python -m marketrics.cli.indicator_calculate -t AAPL --date 2026-06-29
```

Data musi mieć format `YYYY-MM-DD`. Serwis wybiera najnowsze dostępne dane
z datą nie większą niż podana data.

## Sprawdzanie pomocy

Każda komenda oparta na `click` obsługuje `--help`.

```bash
PYTHONPATH=src .venv/bin/python -m marketrics.cli.basic_data_import --help
PYTHONPATH=src .venv/bin/python -m marketrics.cli.price_data_import --help
PYTHONPATH=src .venv/bin/python -m marketrics.cli.dolt_repo --help
PYTHONPATH=src .venv/bin/python -m marketrics.cli.dolt_repo prepare --help
PYTHONPATH=src .venv/bin/python -m marketrics.cli.dolt_repo serve --help
PYTHONPATH=src .venv/bin/python -m marketrics.cli.dolt_import --help
PYTHONPATH=src .venv/bin/python -m marketrics.cli.dolt_import sync --help
PYTHONPATH=src .venv/bin/python -m marketrics.cli.dolt_import backfill --help
PYTHONPATH=src .venv/bin/python -m marketrics.cli.indicator_calculate --help
```

## Najczęstsze problemy

`ModuleNotFoundError: No module named 'marketrics'`

Brakuje `PYTHONPATH=src` albo odpalasz komendę z innego katalogu niż główny
katalog projektu.

`KeyError: 'DOLT_HOST'`

Brakuje zmiennych `DOLT_*` w `.env`. Są wymagane już przy starcie aplikacji,
nawet gdy uruchamiasz komendę niezwiązaną bezpośrednio z Dolt.

`Cannot find instrument ...`

Ticker nie istnieje jeszcze w tabeli instrumentów. Najpierw dodaj instrument
do bazy albo uruchom migracje/seedy, które go tworzą.

Problem z połączeniem do MySQL

Jeżeli błąd dotyczy głównej bazy aplikacji, sprawdź, czy kontener działa:

```bash
docker compose ps
```

Jeżeli nie działa, uruchom go:

```bash
docker compose up -d mysql
```

Jeżeli błąd pojawia się przy `dolt_import` i `.env` ma `DOLT_PORT=3308`,
sprawdź, czy działa Dolt SQL Server:

```bash
lsof -nP -iTCP:3308 -sTCP:LISTEN
```

Jeżeli nic nie zwraca, uruchom Dolt SQL Server:

```bash
PYTHONPATH=src .venv/bin/python -m marketrics.cli.dolt_repo serve --repository earnings
```
