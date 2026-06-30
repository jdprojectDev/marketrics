# Wskaźniki

Wskaźniki są liczone dla jednego instrumentu i jednej daty. Serwis bierze
najnowsze dostępne dane z datą nie większą niż podana data.

## Forward Earnings Yield

Nazwa w kodzie:

```text
forward_earnings_yield
```

Formuła:

```text
forward_eps / price
```

Pokazuje, ile oczekiwanego zysku przypada na jednostkę ceny akcji. Wyższa
wartość oznacza niższą wycenę względem prognozowanego zysku.

## Price-to-Book

Nazwa w kodzie:

```text
price_to_book
```

Formuła:

```text
price / book_value_per_share
```

Pokazuje, ile rynek płaci za jednostkę wartości księgowej przypadającej na
akcję. Niższa wartość oznacza niższą wycenę względem wartości księgowej.

## EV / Operating Cash Flow

Nazwa w kodzie:

```text
ev_to_operating_cash_flow
```

Formuła:

```text
enterprise_value / net_cash_from_operating_activities
```

Gdzie:

```text
market_cap = price * shares_outstanding
debt = long_term_debt + current_portion_long_term_debt
enterprise_value = market_cap + debt - cash_and_equivalents
```

Pokazuje, ile inwestor płaci za gotówkę generowaną przez podstawową działalność
operacyjną spółki.

## Revenue Growth

Nazwa w kodzie:

```text
revenue_growth
```

Formuła:

```text
(next_year_sales - current_year_sales) / current_year_sales
```

Pokazuje oczekiwany wzrost przychodów między bieżącym rokiem prognozy a
następnym rokiem prognozy.

## Forward Price/Sales

Nazwa w kodzie:

```text
forward_price_sales
```

Formuła:

```text
market_cap / next_year_sales
```

Gdzie:

```text
market_cap = price * shares_outstanding
```

Pokazuje, ile rynek płaci za jednostkę prognozowanych przychodów w następnym
roku.

## Forward P/S to Revenue Growth

Nazwa w kodzie:

```text
forward_ps_to_revenue_growth
```

Formuła:

```text
forward_price_sales / revenue_growth
```

Łączy wycenę względem sprzedaży z oczekiwanym wzrostem przychodów. Niższa
wartość oznacza niższą wycenę względem tempa wzrostu przychodów.

Ten wskaźnik jest liczony tylko wtedy, gdy oczekiwany wzrost przychodów jest
dodatni.
