#!/usr/bin/env python
"""Show number of OSM edits made today by a user with a specific software."""
import argparse
import datetime
import xml.etree.ElementTree as ET

import requests


def main(username: str, software: str, date: str) -> str:
    """
    Return a string showing changes by "user" on "date" with "software".

    "date" must be formatted like "2024-12-31".
    """
    datetime_date = datetime.date.fromisoformat(date)
    start_time = f"{datetime_date}T00:00:00Z"
    end_time = f"{datetime_date + datetime.timedelta(days=1)}T00:00:00Z"

# API-Endpunkt für Changesets
    changeset_url = f"https://api.openstreetmap.org/api/0.6/changesets?display_name={username}&time={start_time},{end_time}"
    response = requests.get(changeset_url, timeout=120)
    root = ET.fromstring(response.content)

    changes = 0
    changesets = 0

    for cs in root.findall("changeset"):
        cs_id = cs.attrib["id"]

        # Check if software was used
        tags = {tag.attrib["k"]: tag.attrib["v"] for tag in cs.findall("tag")}
        editor = tags.get("created_by", "").lower()
        if software.lower() not in editor:
            continue  # Skip if not "software"

        changesets += 1

        # Get changes of this changeset
        diff_url = f"https://api.openstreetmap.org/api/0.6/changeset/{cs_id}/download"
        diff_response = requests.get(diff_url, timeout=120)
        if diff_response.status_code != 200:
            continue

        diff_root = ET.fromstring(diff_response.content)
        for action in diff_root:
            changes += len(action)

    return (f"{username} made {changes} changes in {changesets} changesets "
            f"with {software} on {date}.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--user", "-u", default="rompe",
        help="The OpenStreetMap user, default: %(default)s")
    parser.add_argument(
        "--software", "-s", default="StreetComplete",
        help="The software used by the user, default: %(default)s")
    parser.add_argument(
        "--date", "-d", default=str(datetime.date.today()),
        help="The date in ISO8601 format, default: %(default)s")
    arguments = parser.parse_args()
    print(main(username=arguments.user, software=arguments.software,
               date=arguments.date))
