## Migracje

Twrzoenie migracji:

```
  PYTHONPATH=src .venv/bin/alembic revision -m "seed initial exchanges and instruments"
```

 tworzenie nowej migracji z modeli:

```
  PYTHONPATH=src alembic revision --autogenerate -m "opis migracji"
```

odpalenie: 

```
PYTHONPATH=src alembic upgrade head
``


Commandy:
```
PYTHONPATH=src python -m marketrics.cli.basic_data_import --ticker AAPL
``