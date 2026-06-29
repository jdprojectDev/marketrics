# Tabele repozytorium earnings

Źródło: `post-no-preference/earnings`

Schemat odczytano z lokalnego serwera Dolt 21 czerwca 2026 r. dla commita
`1i7kne67jb97eiii1q85c1q3t7ikekp9` (`eps_history 2026-05-24 update`).

Repozytorium zawiera dane finansowe spółek identyfikowanych przez ticker
`act_symbol`. Opisy znaczenia kolumn poniżej wynikają z ich nazw i zawartości.
Repozytorium nie udostępnia komentarzy do kolumn, dlatego przed importem trzeba
osobno potwierdzić walutę, jednostki kwot oraz znaczenie dat u autora źródła.

## Podsumowanie

| Tabela | Liczba rekordów | Zakres dat | Zawartość |
|---|---:|---|---|
| `balance_sheet_assets` | 256 539 | 2012-10-31 - 2026-03-31 | Co spółka posiadała na koniec kwartału lub roku |
| `balance_sheet_equity` | 256 539 | 2012-10-31 - 2026-03-31 | Jaka część majątku spółki należała do akcjonariuszy |
| `balance_sheet_liabilities` | 256 539 | 2012-10-31 - 2026-03-31 | Ile i komu spółka była winna na koniec okresu |
| `cash_flow_statement` | 138 242 | 2012-10-31 - 2026-04-30 | Skąd spółka otrzymała gotówkę i na co ją wydała |
| `earnings_calendar` | 113 556 | 2020-01-22 - 2026-07-01 | Kiedy spółka publikuje wyniki finansowe |
| `eps_estimate` | 6 868 460 | 2017-10-26 - 2026-05-24 | Jak analitycy przewidywali przyszły zysk na akcję |
| `eps_history` | 164 516 | 2016-07-31 - 2026-04-30 | Jaki był faktyczny zysk na akcję i jaka była prognoza |
| `income_statement` | 243 882 | 2012-10-31 - 2026-03-31 | Ile spółka zarobiła, wydała i ostatecznie zyskała |
| `rank_score` | 1 717 115 | 2017-10-26 - 2026-05-24 | Jak źródło oceniało spółkę w różnych kategoriach |
| `sales_estimate` | 6 868 460 | 2017-10-26 - 2026-05-24 | Jak analitycy przewidywali przyszłą sprzedaż spółki |

Liczby rekordów i zakresy dat opisują stan wskazanego commita i zmienią się po
`dolt pull`.

## Wspólne pola

- `act_symbol` - ticker instrumentu; nie zawiera osobnego identyfikatora giełdy.
- `date` - zależnie od tabeli data okresu finansowego, wydarzenia albo wykonania
  prognozy. Nie należy mapować jej automatycznie na jedno pole docelowe.
- `period` - rodzaj okresu. W sprawozdaniach przyjmuje `Quarter` albo `Year`, a
  w prognozach `Current Quarter`, `Next Quarter`, `Current Year` albo `Next Year`.
- Większość wartości finansowych może mieć `NULL`.
- `PRI` w kolumnie "Klucz" oznacza część złożonego klucza głównego.

## `balance_sheet_assets`

Pokazuje, co spółka posiadała na koniec danego kwartału albo roku. Są tu między
innymi gotówka, należności, zapasy, nieruchomości i łączna wartość aktywów.
Jeden rekord opisuje jedną spółkę i jeden okres. Klucz główny:
`(date, act_symbol, period)`.

| Kolumna | Typ | NULL | Klucz | Znaczenie |
|---|---|---:|---|---|
| `date` | `date` | nie | PRI | Data okresu finansowego |
| `act_symbol` | `varchar(64)` | nie | PRI | Ticker spółki |
| `period` | `varchar(64)` | nie | PRI | `Quarter` albo `Year` |
| `cash_and_equivalents` | `decimal(24,0)` | tak | | Gotówka i ekwiwalenty gotówki |
| `receivables` | `decimal(24,0)` | tak | | Należności |
| `notes_receivable` | `decimal(24,0)` | tak | | Należności wekslowe |
| `inventories` | `decimal(24,0)` | tak | | Zapasy |
| `other_current_assets` | `decimal(24,0)` | tak | | Pozostałe aktywa obrotowe |
| `total_current_assets` | `decimal(24,0)` | tak | | Aktywa obrotowe razem |
| `net_property_and_equipment` | `decimal(24,0)` | tak | | Rzeczowe aktywa trwałe netto |
| `investments_and_advances` | `decimal(24,0)` | tak | | Inwestycje i zaliczki |
| `other_non_current_assets` | `decimal(24,0)` | tak | | Pozostałe aktywa trwałe |
| `deferred_charges` | `decimal(24,0)` | tak | | Rozliczenia międzyokresowe kosztów |
| `intangibles` | `decimal(24,0)` | tak | | Wartości niematerialne |
| `deposits_and_other_assets` | `decimal(24,0)` | tak | | Depozyty i inne aktywa |
| `total_assets` | `decimal(24,0)` | tak | | Aktywa razem |

## `balance_sheet_equity`

Pokazuje wartość majątku przypadającą akcjonariuszom po odjęciu zobowiązań.
Zawiera między innymi kapitał akcyjny, zyski zatrzymane, akcje własne oraz liczbę
akcji w obrocie. Jeden rekord opisuje jedną spółkę i jeden kwartał albo rok.
Klucz główny: `(act_symbol, date, period)`.

| Kolumna | Typ | NULL | Klucz | Znaczenie |
|---|---|---:|---|---|
| `act_symbol` | `varchar(64)` | nie | PRI | Ticker spółki |
| `date` | `date` | nie | PRI | Data okresu finansowego |
| `period` | `varchar(64)` | nie | PRI | `Quarter` albo `Year` |
| `preferred_stock` | `decimal(24,0)` | tak | | Kapitał z akcji uprzywilejowanych |
| `common_stock` | `decimal(24,0)` | tak | | Kapitał z akcji zwykłych |
| `capital_surplus` | `decimal(24,0)` | tak | | Nadwyżka kapitałowa |
| `retained_earnings` | `decimal(24,0)` | tak | | Zyski zatrzymane |
| `other_equity` | `decimal(24,0)` | tak | | Pozostałe składniki kapitału |
| `treasury_stock` | `decimal(24,0)` | tak | | Akcje własne |
| `total_equity` | `decimal(24,0)` | tak | | Kapitał własny razem |
| `total_liabilities_and_equity` | `decimal(24,0)` | tak | | Zobowiązania i kapitał razem |
| `shares_outstanding` | `decimal(24,0)` | tak | | Liczba akcji w obrocie |
| `book_value_per_share` | `decimal(16,2)` | tak | | Wartość księgowa na akcję |

## `balance_sheet_liabilities`

Pokazuje długi i inne kwoty, które spółka musi zapłacić. Rozdziela między innymi
zobowiązania krótkoterminowe, dług długoterminowy, podatki i leasing. Jeden
rekord opisuje stan zobowiązań jednej spółki na koniec kwartału albo roku.
Klucz główny: `(act_symbol, date, period)`.

| Kolumna | Typ | NULL | Klucz | Znaczenie |
|---|---|---:|---|---|
| `act_symbol` | `varchar(64)` | nie | PRI | Ticker spółki |
| `date` | `date` | nie | PRI | Data okresu finansowego |
| `period` | `varchar(64)` | nie | PRI | `Quarter` albo `Year` |
| `notes_payable` | `decimal(24,0)` | tak | | Zobowiązania wekslowe |
| `accounts_payable` | `decimal(24,0)` | tak | | Zobowiązania handlowe |
| `current_portion_long_term_debt` | `decimal(24,0)` | tak | | Bieżąca część długu długoterminowego |
| `current_portion_capital_leases` | `decimal(24,0)` | tak | | Bieżąca część leasingu kapitałowego |
| `accrued_expenses` | `decimal(24,0)` | tak | | Naliczone koszty |
| `income_taxes_payable` | `decimal(24,0)` | tak | | Podatek dochodowy do zapłaty |
| `other_current_liabilities` | `decimal(24,0)` | tak | | Pozostałe zobowiązania krótkoterminowe |
| `total_current_liabilities` | `decimal(24,0)` | tak | | Zobowiązania krótkoterminowe razem |
| `mortgages` | `decimal(24,0)` | tak | | Zobowiązania hipoteczne |
| `deferred_taxes_or_income` | `decimal(24,0)` | tak | | Odroczone podatki lub przychody |
| `convertible_debt` | `decimal(24,0)` | tak | | Dług zamienny |
| `long_term_debt` | `decimal(24,0)` | tak | | Dług długoterminowy |
| `non_current_capital_leases` | `decimal(24,0)` | tak | | Długoterminowy leasing kapitałowy |
| `other_non_current_liabilities` | `decimal(24,0)` | tak | | Pozostałe zobowiązania długoterminowe |
| `minority_interest` | `decimal(24,0)` | tak | | Udziały mniejszości |
| `total_liabilities` | `decimal(24,0)` | tak | | Zobowiązania razem |

## `cash_flow_statement`

Pokazuje rzeczywisty przepływ gotówki: ile pieniędzy spółka otrzymała i wydała
w ramach działalności operacyjnej, inwestycji oraz finansowania. Dzięki tej
tabeli można sprawdzić, dlaczego stan gotówki wzrósł albo spadł. Jeden rekord
opisuje jedną spółkę i jeden kwartał albo rok. Klucz główny:
`(act_symbol, date, period)`.

| Kolumna | Typ | NULL | Klucz | Znaczenie |
|---|---|---:|---|---|
| `act_symbol` | `varchar(64)` | nie | PRI | Ticker spółki |
| `date` | `date` | nie | PRI | Data okresu finansowego |
| `period` | `varchar(64)` | nie | PRI | `Quarter` albo `Year` |
| `net_income` | `decimal(24,0)` | tak | | Zysk netto |
| `depreciation_amortization_and_depletion` | `decimal(24,0)` | tak | | Amortyzacja i umorzenie |
| `net_change_from_assets` | `decimal(24,0)` | tak | | Zmiana netto wynikająca z aktywów |
| `net_cash_from_discontinued_operations` | `decimal(24,0)` | tak | | Gotówka netto z działalności zaniechanej |
| `other_operating_activities` | `decimal(24,0)` | tak | | Pozostałe przepływy operacyjne |
| `net_cash_from_operating_activities` | `decimal(24,0)` | tak | | Przepływy operacyjne netto |
| `property_and_equipment` | `decimal(24,0)` | tak | | Przepływy dotyczące rzeczowych aktywów trwałych |
| `acquisition_of_subsidiaries` | `decimal(24,0)` | tak | | Nabycia jednostek zależnych |
| `investments` | `decimal(24,0)` | tak | | Przepływy inwestycyjne |
| `other_investing_activities` | `decimal(24,0)` | tak | | Pozostałe przepływy inwestycyjne |
| `net_cash_from_investing_activities` | `decimal(24,0)` | tak | | Przepływy inwestycyjne netto |
| `issuance_of_capital_stock` | `decimal(24,0)` | tak | | Emisja akcji |
| `issuance_of_debt` | `decimal(24,0)` | tak | | Emisja długu |
| `increase_short_term_debt` | `decimal(24,0)` | tak | | Wzrost zadłużenia krótkoterminowego |
| `payment_of_dividends_and_other_distributions` | `decimal(24,0)` | tak | | Dywidendy i inne wypłaty |
| `other_financing_activities` | `decimal(24,0)` | tak | | Pozostałe przepływy finansowe |
| `net_cash_from_financing_activities` | `decimal(24,0)` | tak | | Przepływy finansowe netto |
| `effect_of_exchange_rate_changes` | `decimal(24,0)` | tak | | Wpływ zmian kursów walut |
| `net_change_in_cash_and_equivalents` | `decimal(24,0)` | tak | | Zmiana netto gotówki i jej ekwiwalentów |
| `cash_at_beginning_of_period` | `decimal(24,0)` | tak | | Gotówka na początku okresu |
| `cash_at_end_of_period` | `decimal(24,0)` | tak | | Gotówka na końcu okresu |
| `diluted_net_eps` | `decimal(16,2)` | tak | | Rozwodniony zysk netto na akcję |

## `earnings_calendar`

Zawiera daty, w których spółki opublikowały albo mają opublikować wyniki
finansowe. Pole `when` informuje, czy publikacja następuje przed otwarciem czy po
zamknięciu rynku. Jeden rekord to jeden termin publikacji wyników danej spółki.
Klucz główny: `(act_symbol, date)`.

| Kolumna | Typ | NULL | Klucz | Znaczenie |
|---|---|---:|---|---|
| `act_symbol` | `varchar(64)` | nie | PRI | Ticker spółki |
| `date` | `date` | nie | PRI | Planowana albo historyczna data publikacji wyników |
| `when` | `text` | tak | | `Before market open`, `After market close` albo `NULL` |

## `eps_estimate`

Pokazuje, jak analitycy przewidywali przyszły zysk spółki przypadający na jedną
akcję (EPS). Jeden rekord mówi, jaka była średnia, najniższa i najwyższa prognoza
oraz ilu analityków ją przygotowało w konkretnym dniu. Prognozy są zapisywane
wielokrotnie, dlatego można sprawdzić, jak oczekiwania zmieniały się w czasie.
Klucz główny: `(date, act_symbol, period)`.

| Kolumna | Typ | NULL | Klucz | Znaczenie |
|---|---|---:|---|---|
| `date` | `date` | nie | PRI | Data wykonania migawki prognozy |
| `act_symbol` | `varchar(64)` | nie | PRI | Ticker spółki |
| `period` | `varchar(64)` | nie | PRI | Bieżący/następny kwartał albo rok |
| `period_end_date` | `date` | tak | | Data końca prognozowanego okresu |
| `consensus` | `decimal(7,2)` | tak | | Konsensus prognoz EPS |
| `recent` | `decimal(7,2)` | tak | | Najnowsza prognoza EPS |
| `count` | `smallint` | tak | | Liczba prognoz analityków |
| `high` | `decimal(7,2)` | tak | | Najwyższa prognoza EPS |
| `low` | `decimal(7,2)` | tak | | Najniższa prognoza EPS |
| `year_ago` | `decimal(7,2)` | tak | | EPS z analogicznego okresu rok wcześniej |

## `eps_history`

Pozwala porównać faktyczny zysk na akcję (EPS) opublikowany przez spółkę z
prognozą analityków. Dzięki temu można sprawdzić, czy wyniki przebiły oczekiwania,
były zgodne z prognozą czy okazały się słabsze. Jeden rekord opisuje jedną spółkę
i jeden zakończony okres finansowy. Klucz główny:
`(act_symbol, period_end_date)`.

| Kolumna | Typ | NULL | Klucz | Znaczenie |
|---|---|---:|---|---|
| `act_symbol` | `varchar(64)` | nie | PRI | Ticker spółki |
| `period_end_date` | `date` | nie | PRI | Data końca raportowanego okresu |
| `reported` | `decimal(16,2)` | tak | | Raportowany EPS |
| `estimate` | `decimal(16,2)` | tak | | Prognozowany EPS |

## `income_statement`

Pokazuje wyniki działalności spółki w kwartale albo roku: przychody, koszty,
podatki i końcowy zysk lub stratę. W przeciwieństwie do bilansu opisuje to, co
wydarzyło się przez cały okres, a nie stan w jednym dniu. Jeden rekord opisuje
jedną spółkę i jeden okres. Klucz główny: `(act_symbol, date, period)`.

| Kolumna | Typ | NULL | Klucz | Znaczenie |
|---|---|---:|---|---|
| `act_symbol` | `varchar(64)` | nie | PRI | Ticker spółki |
| `date` | `date` | nie | PRI | Data okresu finansowego |
| `period` | `varchar(64)` | nie | PRI | `Quarter` albo `Year` |
| `sales` | `decimal(24,0)` | tak | | Przychody ze sprzedaży |
| `cost_of_goods` | `decimal(24,0)` | tak | | Koszt sprzedanych produktów lub usług |
| `gross_profit` | `decimal(24,0)` | tak | | Zysk brutto na sprzedaży |
| `selling_administrative_depreciation_amortization_expenses` | `decimal(24,0)` | tak | | Koszty sprzedaży, administracyjne i amortyzacja |
| `income_after_depreciation_and_amortization` | `decimal(24,0)` | tak | | Wynik po amortyzacji |
| `non_operating_income` | `decimal(24,0)` | tak | | Wynik pozaoperacyjny |
| `interest_expense` | `decimal(24,0)` | tak | | Koszty odsetkowe |
| `pretax_income` | `decimal(24,0)` | tak | | Zysk przed opodatkowaniem |
| `income_taxes` | `decimal(24,0)` | tak | | Podatek dochodowy |
| `minority_interest` | `decimal(24,0)` | tak | | Wynik przypisany udziałom mniejszości |
| `investment_gains` | `decimal(24,0)` | tak | | Zyski z inwestycji |
| `other_income` | `decimal(24,0)` | tak | | Pozostałe przychody lub wynik |
| `income_from_continuing_operations` | `decimal(24,0)` | tak | | Wynik z działalności kontynuowanej |
| `extras_and_discontinued_operations` | `decimal(24,0)` | tak | | Pozycje nadzwyczajne i działalność zaniechana |
| `net_income` | `decimal(24,0)` | tak | | Zysk netto |
| `income_before_depreciation_and_amortization` | `decimal(24,0)` | tak | | Wynik przed amortyzacją |
| `depreciation_and_amortization` | `decimal(24,0)` | tak | | Amortyzacja |
| `average_shares` | `decimal(24,0)` | tak | | Średnia liczba akcji |
| `diluted_eps_before_non_recurring_items` | `decimal(16,2)` | tak | | Rozwodniony EPS przed zdarzeniami jednorazowymi |
| `diluted_net_eps` | `decimal(16,2)` | tak | | Rozwodniony EPS netto |

## `rank_score`

Zawiera oceny nadane spółce przez źródło w konkretnym dniu. Osobno oceniane są
wartość, wzrost i momentum, a `vgm` łączy te trzy kategorie. Kolejne rekordy
pozwalają śledzić zmianę ocen w czasie. Klucz główny: `(date, act_symbol)`.

| Kolumna | Typ | NULL | Klucz | Znaczenie |
|---|---|---:|---|---|
| `date` | `date` | nie | PRI | Data wykonania oceny |
| `act_symbol` | `varchar(64)` | nie | PRI | Ticker spółki |
| `rank` | `text` | tak | | Ogólny ranking źródła |
| `value` | `text` | tak | | Ocena wartości spółki |
| `growth` | `text` | tak | | Ocena wzrostu |
| `momentum` | `text` | tak | | Ocena momentum |
| `vgm` | `text` | tak | | Łączna ocena Value-Growth-Momentum |

Pola ocen mają typ `text`, dlatego przed importem trzeba sprawdzić ich możliwe
wartości i dopiero wtedy zdecydować, czy docelowo przechowywać tekst, enum czy
liczbę.

## `sales_estimate`

Pokazuje, jak analitycy przewidywali przyszłe przychody ze sprzedaży spółki.
Jeden rekord mówi, jaka była średnia, najniższa i najwyższa prognoza oraz ilu
analityków ją przygotowało w konkretnym dniu. Prognozy są zapisywane wielokrotnie,
dlatego można obserwować zmianę oczekiwań przed publikacją wyników. Klucz główny:
`(date, act_symbol, period)`.

| Kolumna | Typ | NULL | Klucz | Znaczenie |
|---|---|---:|---|---|
| `date` | `date` | nie | PRI | Data wykonania migawki prognozy |
| `act_symbol` | `varchar(64)` | nie | PRI | Ticker spółki |
| `period` | `varchar(64)` | nie | PRI | Bieżący/następny kwartał albo rok |
| `period_end_date` | `date` | tak | | Data końca prognozowanego okresu |
| `consensus` | `bigint` | tak | | Konsensus prognoz sprzedaży |
| `count` | `smallint` | tak | | Liczba prognoz analityków |
| `high` | `bigint` | tak | | Najwyższa prognoza sprzedaży |
| `low` | `bigint` | tak | | Najniższa prognoza sprzedaży |
| `year_ago` | `bigint` | tak | | Sprzedaż z analogicznego okresu rok wcześniej |

## Uwagi przed projektowaniem importu

1. `act_symbol` nie wystarcza do pewnego połączenia z `instrument`, jeśli ten sam
   ticker występuje na kilku giełdach. Potrzebna jest jawna reguła mapowania.
2. `eps_estimate` i `sales_estimate` są historią codziennych migawek, a nie tylko
   najnowszym stanem. Ich pełny import obejmuje po około 6,9 mln rekordów.
3. `date` ma inne znaczenie w kalendarzu, sprawozdaniach i prognozach. W modelach
   Marketrics warto użyć dokładniejszych nazw, np. `snapshot_date`,
   `period_end_date` i `report_date`.
4. Kwoty nie mają w schemacie kolumny waluty ani jednostki. Nie należy zakładać,
   że wszystkie rekordy są bezpośrednio porównywalne.
5. Klucze główne źródła nadają się jako punkt wyjścia dla kluczy upsertu, ale
   docelowy klucz powinien również uwzględniać jednoznaczne `instrument_id`.
