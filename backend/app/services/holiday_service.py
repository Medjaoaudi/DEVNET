import json
from datetime import datetime
from urllib.error import URLError
from urllib.request import Request, urlopen

from app.exceptions import AppError, ValidationError
from app.utils.mongo import parse_date

HOLIDAY_API_URL = "https://calendrier.api.gouv.fr/jours-feries/metropole/{year}.json"
USER_AGENT = "MEAN-Medical-App/1.0"

_cache: dict[int, dict[str, str]] = {}


def _fetch_holidays(year: int) -> dict[str, str]:
    if year in _cache:
        return _cache[year]

    url = HOLIDAY_API_URL.format(year=year)
    request = Request(url, headers={"User-Agent": USER_AGENT})

    try:
        with urlopen(request, timeout=10) as response:
            holidays = json.loads(response.read().decode("utf-8"))
    except URLError as error:
        raise AppError(
            "Impossible de recuperer les jours feries depuis l'API externe.",
            502,
        ) from error
    except (json.JSONDecodeError, TimeoutError) as error:
        raise AppError(
            "Reponse invalide de l'API des jours feries.",
            502,
        ) from error

    if not isinstance(holidays, dict):
        raise AppError("Format inattendu de l'API des jours feries.", 502)

    _cache[year] = holidays
    return holidays


def get_holidays(year: int) -> dict:
    if year < 1900 or year > 2100:
        raise ValidationError("Annee invalide.")

    holidays = _fetch_holidays(year)
    items = [{"date": date, "name": name} for date, name in sorted(holidays.items())]
    return {"year": year, "holidays": items, "source": "calendrier.api.gouv.fr"}


def check_holiday(date_value: str | None) -> dict:
    if not date_value:
        raise ValidationError("Le parametre 'date' est obligatoire (YYYY-MM-DD).")

    parsed = parse_date(date_value, "Date")
    date_key = parsed.date().isoformat()
    holidays = _fetch_holidays(parsed.year)
    name = holidays.get(date_key)

    return {
        "date": date_key,
        "isHoliday": name is not None,
        "name": name,
        "source": "calendrier.api.gouv.fr",
    }
