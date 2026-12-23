"""Schedule tomorrow's dua on X through Buffer's free API, shortly after a prayer time.

Runs once a day from GitHub Actions. Working a day ahead means a run that GitHub
starts hours late still posts on time. Needs one secret: BUFFER_API_KEY.
"""
import datetime as dt
import json
import os
import sys
import urllib.parse
import urllib.request
from pathlib import Path
from zoneinfo import ZoneInfo

CLOSING = "صدقة جارية عن والديّ رحمهم الله"
BUFFER_URL = "https://api.buffer.com"
TZ = ZoneInfo(os.environ.get("TIMEZONE", "Asia/Riyadh"))
CITY = os.environ.get("CITY", "Riyadh")
COUNTRY = os.environ.get("COUNTRY", "Saudi Arabia")
PRAYER = os.environ.get("PRAYER", "Asr")  # Fajr, Dhuhr, Asr, Maghrib, Isha
OFFSET_MIN = int(os.environ.get("OFFSET_MINUTES", "20"))
# Used only if the prayer-times service is unreachable.
FALLBACK = {"Fajr": "05:45", "Dhuhr": "12:45", "Asr": "16:00", "Maghrib": "18:10", "Isha": "21:00"}
START_DATE = dt.date(2026, 12, 20)  # day 0 of the rotation


def http_json(url, data=None, headers=None):
    req = urllib.request.Request(url, data=data, headers=headers or {})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode())


def load_duas():
    lines = Path(__file__).with_name("duas.txt").read_text(encoding="utf-8").splitlines()
    duas = [l.strip() for l in lines if l.strip() and not l.lstrip().startswith("#")]
    if not duas:
        sys.exit("duas.txt is empty")
    return duas


def prayer_time(day):
    try:
        url = (
            f"https://api.aladhan.com/v1/timingsByCity/{day:%d-%m-%Y}?"
            + urllib.parse.urlencode({"city": CITY, "country": COUNTRY, "method": 4})
        )  # method 4 = Umm al-Qura
        hhmm = http_json(url)["data"]["timings"][PRAYER][:5]
    except Exception as e:  # noqa: BLE001
        print(f"prayer times unavailable ({e}); using fallback")
        hhmm = FALLBACK[PRAYER]
    h, m = map(int, hhmm.split(":"))
    return dt.datetime.combine(day, dt.time(h, m), TZ)


def gql(query, variables=None):
    key = os.environ["BUFFER_API_KEY"]
    body = json.dumps({"query": query, "variables": variables or {}}).encode()
    res = http_json(
        BUFFER_URL,
        data=body,
        headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
    )
    if res.get("errors"):
        sys.exit(f"Buffer error: {res['errors']}")
    return res["data"]


def x_channel_id():
    if os.environ.get("BUFFER_CHANNEL_ID"):
        return os.environ["BUFFER_CHANNEL_ID"]
    orgs = gql("query { account { organizations { id name } } }")["account"]["organizations"]
    for org in orgs:
        org_id = json.dumps(org["id"])  # quoted string literal
        chans = gql(
            "query { channels(input: {organizationId: %s}) { id name service } }" % org_id
        )["channels"]
        for c in chans:
            if c["service"].lower() in ("twitter", "x"):
                print(f"using X channel: {c['name']}")
                return c["id"]
    sys.exit("No X channel found in Buffer")


def main():
    day = dt.datetime.now(TZ).date() + dt.timedelta(days=1)
    duas = load_duas()
    dua = duas[(day - START_DATE).days % len(duas)]
    text = f"{dua}\n\n{CLOSING}"

    due = prayer_time(day) + dt.timedelta(minutes=OFFSET_MIN)
    due_utc = due.astimezone(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.000Z")

    print(f"post at {due:%Y-%m-%d %H:%M} ({TZ.key}):\n{text}")
    if os.environ.get("DRY_RUN") == "true":
        print("dry run: nothing sent")
        return

    # Values are inlined (strings JSON-quoted, enums bare) so no input type name is needed.
    mutation = """mutation {
      createPost(input: {
        text: %s
        channelId: %s
        schedulingType: automatic
        mode: customScheduled
        dueAt: %s
      }) {
        ... on PostActionSuccess { post { id } }
        ... on MutationError { message }
      }
    }""" % (json.dumps(text, ensure_ascii=False), json.dumps(x_channel_id()), json.dumps(due_utc))
    res = gql(mutation)["createPost"]
    if "message" in res:
        if "same content is already scheduled" in res["message"]:
            print(f"already scheduled, nothing to do: {res['message']}")
            return
        sys.exit(f"Buffer refused the post: {res['message']}")
    print(f"scheduled, Buffer post id {res['post']['id']}")


if __name__ == "__main__":
    main()
