def eligible(alert, now):
    return now >= alert["release"]


def preview(alerts, now):
    return [a["event"] for a in alerts if eligible(a, now)]


def submit(alerts, now, send):
    rows = []
    seen = set()
    for alert in alerts:
        key = (alert["stream"], alert["event"])
        if not eligible(alert, now) or key in seen:
            continue
        seen.add(key)
        try:
            send(alert)
        except OSError as error:
            rows.append(("error", str(error)))
        else:
            rows.append(("sent", alert["title"]))
    return rows
