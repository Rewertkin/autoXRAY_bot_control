"""Выгрузка трафика в CSV."""

from __future__ import annotations

import csv
import io

from . import fmt

MB = 1024**2


def traffic_csv(rows: list[tuple[str, int, int, int]]) -> bytes:
    """Почасовые строки (имя, час, up, down) -> CSV по дням в целых МБ.

    Разделитель ";" и UTF-8 с BOM: так файл сразу открывается в Excel с русскими настройками.
    """
    hour_day: dict[int, str] = {}
    days: dict[tuple[str, str], list[int]] = {}
    for name, hour, up, down in rows:
        date = hour_day.get(hour)
        if date is None:
            date = hour_day[hour] = fmt.day_iso(hour)
        pair = days.setdefault((date, name), [0, 0])
        pair[0] += up
        pair[1] += down
    buf = io.StringIO()
    writer = csv.writer(buf, delimiter=";")
    writer.writerow(["date", "client", "up_mb", "down_mb", "total_mb"])
    # округляем уже дневные суммы, а не отдельные часы
    for (date, name), (up, down) in sorted(days.items()):
        writer.writerow([date, name, round(up / MB), round(down / MB), round((up + down) / MB)])
    return buf.getvalue().encode("utf-8-sig")
