"""Localized date formatting utilities."""

from datetime import date


# Month names for supported languages.
MONTHS = {
    "en": {
        1: "January",
        2: "February",
        3: "March",
        4: "April",
        5: "May",
        6: "June",
        7: "July",
        8: "August",
        9: "September",
        10: "October",
        11: "November",
        12: "December",
    },
    "ru": {
        1: "января",
        2: "февраля",
        3: "марта",
        4: "апреля",
        5: "мая",
        6: "июня",
        7: "июля",
        8: "августа",
        9: "сентября",
        10: "октября",
        11: "ноября",
        12: "декабря",
    },
    "lv": {
        1: "janvāris",
        2: "februāris",
        3: "marts",
        4: "aprīlis",
        5: "maijs",
        6: "jūnijs",
        7: "jūlijs",
        8: "augusts",
        9: "septembris",
        10: "oktobris",
        11: "novembris",
        12: "decembris",
    },
}


def _get_months(language: str) -> dict[int, str]:
    """Retrieve month names for the selected language."""

    months = MONTHS.get(language)

    if months is None:
        raise ValueError(f"Unsupported language: {language}")

    return months


def format_month_year(value: date, language: str) -> str:
    """Format a date as month and year."""

    return f"{_get_months(language)[value.month]} {value.year}"


def format_full_date(value: date, language: str) -> str:
    """Format a date with day, month, and year."""

    return f"{value.day} {_get_months(language)[value.month]} {value.year}"


def format_year(value: date) -> str:
    """Format a date as a year."""

    return str(value.year)