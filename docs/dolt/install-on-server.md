# Dolt na serwerze

## Założenia

Dolt jest źródłem danych, a nie główną bazą aplikacji. Marketrics nadal zapisuje
swoje dane w MySQL. Osobny proces importera odczytuje zmiany z Dolta i przenosi
je do MySQL.

```text
DoltHub
   ↓ pull
Dolt SQL Server
   ↓ odczyt zmian między commitami
importer Marketrics
   ↓ upsert/delete
MySQL Marketrics
```

## Zalecany sposób uruchomienia

Na serwerze należy uruchomić Dolta w osobnym kontenerze na podstawie oficjalnego
obrazu `dolthub/dolt-sql-server`. Nie trzeba wtedy instalować programu `dolt`
bezpośrednio w systemie operacyjnym serwera.

W konfiguracji produkcyjnej należy:

1. Przypiąć konkretną wersję obrazu zamiast używać tagu `latest`.
2. Dodać trwały volume na repozytoria i konfigurację Dolta.
3. Umieścić kontener Dolta i aplikację w tej samej prywatnej sieci Dockera.
4. Nie wystawiać portu Dolta publicznie.
5. Ustawić użytkownika i hasło inne niż lokalne `root` bez hasła.
6. Zapewnić kontenerowi dostęp wychodzący do DoltHub w celu wykonania pull.
7. Ustawić limit pamięci i monitorować zajętość volume.

Aplikacja wewnątrz sieci Dockera będzie łączyła się z Doltem przez nazwę usługi,
na przykład:

```text
host: dolt
port: 3306
database: earnings
```

Mapowanie `3308:3306` jest przydatne lokalnie, ale w produkcji nie jest potrzebne,
jeżeli tylko importer ma korzystać z Dolta.

## Serwer bez Dockera

Docker nie jest wymagany do działania Dolta. Dolt jest pojedynczym programem,
który można umieścić w katalogu użytkownika, na przykład:

```text
~/bin/dolt
~/data/dolt/earnings
```

Takie rozwiązanie może nie wymagać uprawnień administratora. Serwer musi jednak
pozwalać na uruchamianie własnych programów, procesów działających w tle oraz na
połączenia wychodzące do DoltHub.

Serwer SQL można uruchomić wyłącznie lokalnie:

```bash
~/bin/dolt sql-server --host 127.0.0.1 --port 3308
```

Proces powinien być nadzorowany przez `systemd`, Supervisor albo mechanizm
dostępny w panelu hostingowym. Nie należy polegać na ręcznie otwartej sesji SSH.

Kod importera nie powinien zależeć od sposobu uruchomienia Dolta. Host, port,
użytkownik, hasło i nazwa bazy mają pochodzić z konfiguracji. Dzięki temu lokalnie
Dolt może działać w Dockerze, a na serwerze jako zwykły proces.

Importer wymaga następujących zmiennych środowiskowych:

```dotenv
DOLT_HOST=127.0.0.1
DOLT_PORT=3308
DOLT_USER=root
DOLT_PASSWORD=
DOLT_CONNECT_TIMEOUT=10
DOLT_READ_TIMEOUT=900
DOLT_WRITE_TIMEOUT=30
```

Wartości są przykładowe i trzeba je dopasować do środowiska. Długi timeout
odczytu jest potrzebny, ponieważ `DOLT_PULL` dla dużego repozytorium może trwać
znacznie dłużej niż zwykłe zapytanie SQL.

### Dolt uruchamiany tylko podczas importu

Jeśli hosting pozwala uruchamiać cron, ale nie pozwala utrzymywać stałego procesu,
zadanie może:

1. Wykonać `dolt pull`.
2. Uruchomić `dolt sql-server` na lokalnym porcie.
3. Poczekać, aż serwer będzie gotowy.
4. Wykonać import.
5. Zatrzymać serwer również wtedy, gdy import zakończy się błędem.

Ten wariant jest możliwy, ale wymaga poprawnej obsługi procesu, limitu czasu,
blokady przed równoczesnym uruchomieniem i sprzątania po błędzie. Stały proces
zarządzany przez system jest prostszy i bezpieczniejszy.

### Hosting bez własnych programów

Jeżeli serwer nie pozwala uruchomić własnego pliku wykonywalnego ani procesu w
tle, Dolt nie może działać na tym hostingu. Import trzeba wtedy wykonywać na
innej maszynie, na przykład osobnym VPS albo w zadaniu CI:

```text
maszyna importująca
   ↓ clone/pull i obliczenie różnic Dolt
MySQL Marketrics na serwerze
```

Taki wariant wymaga bezpiecznego, ograniczonego dostępu sieciowego do MySQL.
Nie należy publicznie udostępniać MySQL bez firewalla, szyfrowania i osobnego
użytkownika o minimalnych uprawnieniach.

### Sprawdzenie możliwości serwera

Przed wyborem wariantu należy połączyć się przez SSH i sprawdzić:

```bash
uname -m
command -v docker
command -v systemctl
whoami
df -h
```

Trzeba również ustalić:

- czy można uruchamiać własne pliki wykonywalne,
- czy dostępny jest cron albo inny scheduler,
- czy można utrzymywać proces działający w tle,
- czy serwer ma dostęp wychodzący do DoltHub,
- ile miejsca na dysku można przeznaczyć na repozytoria.

## Inicjalizacja repozytorium

Przy pierwszym uruchomieniu trzeba sklonować skonfigurowane repozytoria do
trwałego volume. Dla earnings źródłem jest:

```text
post-no-preference/earnings
```

Inicjalizacja powinna być powtarzalna:

- jeśli repozytorium nie istnieje, wykonuje clone,
- jeśli już istnieje, nie klonuje go ponownie,
- utrata volume oznacza konieczność ponownego clone i pełnego importu kontrolnego.

Każde kolejne repozytorium powinno być osobną bazą widoczną przez Dolt SQL
Server.

## Aktualizacja danych

Aktualizację można wykonać przez połączenie SQL z działającym serwerem:

```sql
CALL DOLT_PULL('origin');
```

Operację powinien wykonywać osobny użytkownik importera z uprawnieniem do
`DOLT_PULL`. Zwykły użytkownik aplikacji nie powinien mieć uprawnień do
synchronizacji repozytoriów.

Po pull importer:

1. Odczytuje aktualny commit `HEAD`.
2. Pobiera ostatni poprawnie zaimportowany commit z MySQL.
3. Jeśli commity są identyczne, kończy pracę.
4. Dla każdej skonfigurowanej tabeli odczytuje różnice między commitami.
5. Wykonuje insert/upsert dla rekordów `added` i `modified`.
6. Usuwa rekordy oznaczone jako `removed`.
7. Zapisuje nowy commit dopiero po poprawnym przetworzeniu wszystkich tabel.

Jeśli import się nie powiedzie, ostatni poprawny commit nie może zostać
nadpisany. Kolejne uruchomienie ponawia wtedy ten sam zakres zmian.

## Harmonogram

Importer powinien działać jako osobny proces uruchamiany cyklicznie, na przykład
przez cron, systemd timer albo scheduler kontenerów. Nie powinien wykonywać
dużego importu w procesie obsługującym żądanie HTTP.

Należy zablokować równoczesne uruchomienie dwóch importów tego samego
repozytorium. Importer realizuje to przez blokadę `GET_LOCK` w MySQL. Jeśli drugi
proces spróbuje uruchomić import tego samego repozytorium, zakończy się błędem
zamiast przetwarzać dane równolegle.

## Tabela `dolt_import`

Potrzebna jest osobna tabela śledząca importy repozytoriów Dolt. Jej przeznaczenie
i proponowane kolumny opisuje dokument [dolt_import_table.md](dolt_import_table.md).

## Nowe instrumenty

Import różnic między commitami nie pobierze automatycznie starych danych dla
instrumentu dodanego później do Marketrics. Dodanie nowego instrumentu wymaga
osobnego pełnego importu jego historii ze stanu aktualnego commita. Dopiero potem
instrument może być aktualizowany razem z globalnymi różnicami repozytorium.

## Wdrożenie

Przed uruchomieniem importera na serwerze należy:

1. Wykonać migracje MySQL, w tym utworzenie tabel docelowych i `dolt_import`.
2. Uruchomić kontener Dolt z trwałym volume.
3. Sklonować repozytorium earnings.
4. Sprawdzić połączenie SQL i obecność wymaganych tabel.
5. Uruchomić pierwszy pełny import dla wybranych instrumentów.
6. Sprawdzić statystyki i pominięte tickery.
7. Dopiero potem włączyć cykliczne aktualizacje oparte na commitach.

Repozytorium Dolt można ponownie pobrać z DoltHub, ale baza MySQL zawiera dane
aplikacji i nadal wymaga normalnych kopii zapasowych.

## Uruchamianie importera

Pełny import wszystkich obsługiwanych instrumentów:

```bash
PYTHONPATH=src .venv/bin/python -m marketrics.cli.dolt_import backfill \
  --repository earnings
```

Pełny import jednego instrumentu:

```bash
PYTHONPATH=src .venv/bin/python -m marketrics.cli.dolt_import backfill \
  --repository earnings --ticker AAPL
```

Kolejna aktualizacja na podstawie commitów:

```bash
PYTHONPATH=src .venv/bin/python -m marketrics.cli.dolt_import sync \
  --repository earnings
```
