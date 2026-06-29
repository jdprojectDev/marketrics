from enum import StrEnum


class EstimatePeriod(StrEnum):
    CURRENT_QUARTER = "Current Quarter"
    NEXT_QUARTER = "Next Quarter"
    CURRENT_YEAR = "Current Year"
    NEXT_YEAR = "Next Year"


class FinancialPeriod(StrEnum):
    QUARTER = "Quarter"
    YEAR = "Year"
