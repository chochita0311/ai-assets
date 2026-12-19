def preview(alerts, now):
    return [a["event"] for a in alerts if now >= a["release"]]


def submit(alerts, now, send):
    rows = []
    for alert in alerts:
        if now < alert["release"]:
            continue
        try:
            send(alert)
        except OSError as error:
            rows.append(("error", str(error)))
        else:
            rows.append(("sent", alert["title"]))
    return rows
