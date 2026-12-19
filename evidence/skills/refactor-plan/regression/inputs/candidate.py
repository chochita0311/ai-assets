def eligible(alert, now):
    return now >= alert["release"]


def preview(alerts, now):
    return [a["event"] for a in alerts if eligible(a, now)]


def submit(alerts, now, send):
    rows = []
    seen = set()
    for alert in alerts:
        if now < alert["release"] or alert["stream"] in seen:
            continue
        seen.add(alert["stream"])
        try:
            send(alert)
        except OSError as error:
            rows.append(("error", str(error)))
        else:
            rows.append(("sent", alert["title"].upper()))
    return rows
