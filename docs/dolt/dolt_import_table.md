# Tabela `dolt_import`

## Przeznaczenie

`dolt_import` śledzi kolejne importy repozytoriów Dolt do MySQL Marketrics.
Obecna tabela `data_import` jest związana z pojedynczym instrumentem i providerem,
więc nie pasuje do operacji obejmującej całe repozytorium i kilka tabel.

Tabela ma dwa główne zadania:

1. Przechowywać historię poprawnych i nieudanych uruchomień importera.
2. Wskazywać commit, od którego należy pobrać kolejne zmiany.

## Kolumny

| Kolumna | Znaczenie |
|---|---|
| `id` | Identyfikator uruchomienia importu |
| `repository` | Na przykład `post-no-preference/earnings` |
| `database_name` | Nazwa bazy w Dolt SQL Server, np. `earnings` |
| `from_commit` | Poprzedni zaimportowany commit; `NULL` przy pierwszym imporcie |
| `to_commit` | Commit, do którego wykonywany jest import |
| `mode` | `sync` dla aktualizacji lub `backfill` dla pełnego importu |
| `instrument_id` | Importowany instrument; `NULL` dla operacji globalnej |
| `status` | `running`, `success` albo `failed` |
| `started_at` | Czas rozpoczęcia |
| `finished_at` | Czas zakończenia |
| `rows_added` | Liczba dodanych rekordów |
| `rows_updated` | Liczba zmienionych rekordów |
| `rows_removed` | Liczba usuniętych rekordów |
| `rows_skipped` | Liczba pominiętych rekordów, np. nieznany ticker |
| `error_message` | Skrócony opis błędu |

## Wyznaczanie zakresu aktualizacji

Ostatni rekord ze statusem `success` i trybem `sync` dla danego repozytorium
wyznacza commit, od którego zaczyna się następna aktualizacja. Rekordy `backfill`
nie mogą przesuwać globalnego punktu synchronizacji. Nie należy zapisywać
osobnego `last_commit` w konfiguracji aplikacji.

Przykład:

```text
from_commit: abc123
to_commit:   def456
mode:        sync
status:      success
```

Następny import rozpoczyna porównanie od `def456`. Commit `to_commit` można uznać
za zaimportowany dopiero po poprawnym przetworzeniu wszystkich skonfigurowanych
tabel.

Jeśli import zakończy się błędem, rekord otrzymuje status `failed`, ale nie staje
się punktem początkowym kolejnej aktualizacji. Ponowne uruchomienie korzysta z
ostatniego udanego `to_commit`.

## Tryby importu

Znaczenie kombinacji `mode` i `instrument_id`:

| `mode` | `instrument_id` | Operacja |
|---|---:|---|
| `sync` | `NULL` | Globalna aktualizacja repozytorium między commitami |
| `backfill` | wartość | Pełna historia jednego instrumentu |
| `backfill` | `NULL` | Pełna historia wszystkich skonfigurowanych instrumentów |

Backfill jednego instrumentu korzysta z aktualnego `to_commit`, ale nie staje się
punktem początkowym kolejnego globalnego sync.

## Możliwe rozszerzenie

Jeśli szczegółowe statystyki dla każdej tabeli okażą się potrzebne, można później
dodać tabelę `dolt_import_detail` zawierającą liczniki dla pojedynczej tabeli
źródłowej. Nie jest potrzebna w pierwszej wersji.
