import os

import datetime

from app.init_api import init_api

USERNAME = "your@email.com"
PASSWORD = "your_password"

# Rules per activity type
PRIVACY_RULES = {
    "cycling": "subscribers",
    "running": "subscribers",
    "hiking": "subscribers",
}

SINCE_FILE = "./since_datetime.txt"
DEFAULT_DATETIME = datetime.datetime(2025, 1, 1)


def get_since_datetime():
    """
    Read the stored datetime from SINCE_FILE.
    Returns a datetime object or None if the file doesn't exist or is empty.
    """
    if not os.path.exists(SINCE_FILE):
        return DEFAULT_DATETIME

    with open(SINCE_FILE, "r", encoding="utf-8") as f:
        content = f.read().strip()
        return parse_datetime(content)


def parse_datetime(content):
    return datetime.datetime.strptime(content, "%Y-%m-%d %H:%M:%S")


def set_since_datetime(dt):
    """
    Write the given datetime object to SINCE_FILE in 'YYYY-MM-DD HH:MM:SS' format.
    """
    with open(SINCE_FILE, "w", encoding="utf-8") as f:
        f.write(dt.strftime("%Y-%m-%d %H:%M:%S"))


def get_activities(api, since_datetime, limit=10):
    """
    Fetch all activities from newest to oldest until reaching `since_datetime`.

    :param since_datetime: datetime object — oldest allowed start time (inclusive).
    :param limit: Number of activities to fetch per request.
    :return: List of activities (dicts) newer than `since_datetime`.
    """
    offset = 0

    while True:
        batch = api.get_activities(offset, limit)
        if not batch:
            break  # no more data

        for activity in batch:
            start_time = parse_datetime(activity["startTimeLocal"])
            if start_time < since_datetime:
                break
            yield activity

        # Move to next page
        offset += limit


def main():
    api = init_api()

    since_datetime = get_since_datetime()
    print(f"Processing activities since {since_datetime}")
    activities = get_activities(api, since_datetime)
    lastest_activity_start_time = None

    for act in activities:
        act_type = act["activityType"]["typeKey"]
        act_start_local_time = parse_datetime(act["startTimeLocal"])
        if not lastest_activity_start_time:
            lastest_activity_start_time = act_start_local_time
        act_id = act["activityId"]
        act_name = act["activityName"]

        desired_privacy = PRIVACY_RULES.get(act_type)
        if desired_privacy:
            current_privacy = act["privacy"]["typeKey"]
            if desired_privacy != current_privacy:
                print(f"Updating activity {act_type}: {act_name} ({act_id}) to {desired_privacy}")
                api.set_activity_privacy(act_id, desired_privacy.lower())

    if lastest_activity_start_time:
        set_since_datetime(lastest_activity_start_time)


if __name__ == "__main__":
    main()
