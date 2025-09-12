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


def format_distance(distance_meters):
    """Format distance from meters to a readable format."""
    if distance_meters is None:
        return "N/A"
    
    # Convert to kilometers if >= 1000m
    if distance_meters >= 1000:
        return f"{distance_meters / 1000:.2f} km"
    else:
        return f"{distance_meters:.0f} m"


def format_duration(duration_seconds):
    """Format duration from seconds to HH:MM:SS format."""
    if duration_seconds is None:
        return "N/A"
    
    hours = int(duration_seconds // 3600)
    minutes = int((duration_seconds % 3600) // 60)
    seconds = int(duration_seconds % 60)
    
    if hours > 0:
        return f"{hours:02d}:{minutes:02d}:{seconds:02d}"
    else:
        return f"{minutes:02d}:{seconds:02d}"


def print_activity_info(act):
    """Print basic information about an activity."""
    act_type = act["activityType"]["typeKey"]
    act_name = act["activityName"]
    act_start_local_time = parse_datetime(act["startTimeLocal"])
    current_privacy = act["privacy"]["typeKey"]
    
    # Get distance and duration
    distance = act.get("distance")  # in meters
    duration = act.get("duration")  # in seconds
    
    print(f"\n--- Activity Info ---")
    print(f"Name: {act_name}")
    print(f"Type: {act_type}")
    print(f"Start Time: {act_start_local_time}")
    print(f"Distance: {format_distance(distance)}")
    print(f"Duration: {format_duration(duration)}")
    print(f"Current Privacy: {current_privacy}")


def ask_for_confirmation(act_type, act_name, current_privacy, desired_privacy):
    """Ask user for confirmation before updating privacy settings."""
    print(f"Privacy change needed: {current_privacy} → {desired_privacy}")
    
    while True:
        response = input("Update privacy settings? (y/n/q to quit): ").lower().strip()
        if response in ['y', 'yes']:
            return True
        elif response in ['n', 'no']:
            return False
        elif response in ['q', 'quit']:
            print("Quitting...")
            exit(0)
        else:
            print("Please enter 'y' for yes, 'n' for no, or 'q' to quit")


def main():
    api = init_api()

    since_datetime = get_since_datetime()
    print(f"Processing activities since {since_datetime}")
    activities = list(get_activities(api, since_datetime))
    
    if not activities:
        print("No new activities found.")
        return
        
    print(f"Found {len(activities)} activities to process.\n")
    
    lastest_activity_start_time = None
    updated_count = 0
    skipped_count = 0

    for act in activities:
        act_type = act["activityType"]["typeKey"]
        act_start_local_time = parse_datetime(act["startTimeLocal"])
        if not lastest_activity_start_time:
            lastest_activity_start_time = act_start_local_time
        act_id = act["activityId"]
        act_name = act["activityName"]

        print_activity_info(act)

        desired_privacy = PRIVACY_RULES.get(act_type)
        if desired_privacy:
            current_privacy = act["privacy"]["typeKey"]
            if desired_privacy != current_privacy:
                if ask_for_confirmation(act_type, act_name, current_privacy, desired_privacy):
                    print(f"Updating privacy to {desired_privacy}...")
                    api.set_activity_privacy(act_id, desired_privacy.lower())
                    updated_count += 1
                    print("✓ Updated successfully")
                else:
                    print("✗ Skipped")
                    skipped_count += 1
            else:
                print(f"✓ Privacy already set to {current_privacy} (no change needed)")
        else:
            print(f"ℹ No privacy rule defined for activity type '{act_type}'")

    print(f"\n--- Summary ---")
    print(f"Total activities processed: {len(activities)}")
    print(f"Privacy settings updated: {updated_count}")
    print(f"Activities skipped: {skipped_count}")

    if lastest_activity_start_time:
        set_since_datetime(lastest_activity_start_time)
        print(f"Updated since_datetime to: {lastest_activity_start_time}")


if __name__ == "__main__":
    main()
