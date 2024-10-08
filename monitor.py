import os
import json
import requests
from datetime import datetime, timedelta


def make_slack_request(message, webhook_url, retry_count=3, timeout=60):
    message = {
        "blocks": [
            {
                "type": "section",
                "text": {
                    "type": "mrkdwn",
                    "text": message,
                },
            },
        ],
        "icon_emoji": ":farmer::skin-tone-3:",
        "channel": "#agri-kisan-e-mitra-alerts"
    }
    for _ in range(retry_count):
        try:
            requests.post(webhook_url, json=message, timeout=timeout)
            break
        except TimeoutError:
            continue


log_file_pattern = "./data/api_logs/get_bot_response_{yesterday}.json"
monitor_limit = 100
webhook_url = os.environ.get("WEBHOOK_URL", None)

yesterday = (datetime.now() - timedelta(days=1)).strftime("%Y-%m-%d")
api_log_filename = log_file_pattern.format(yesterday=yesterday)

if os.path.exists(api_log_filename):
    with open(api_log_filename, 'r') as file:
        try:
            log_data = []
            for line in file:
                log_data.append(json.loads(line))
            request_count = len(log_data)

            if request_count < monitor_limit:
                make_slack_request(f"Warning: Only {request_count} requests were received on {yesterday}.", webhook_url)
            else:
                make_slack_request(f"All good: {request_count} requests were received on {yesterday}.", webhook_url)
        except json.JSONDecodeError:
            make_slack_request(f"Error: {api_log_filename} is not a valid JSON file.", webhook_url)
else:
    make_slack_request(f"No log file found for {yesterday}.", webhook_url)
