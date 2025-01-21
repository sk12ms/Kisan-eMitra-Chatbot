import json
import os
from collections import Counter
from datetime import datetime, timedelta

import requests


def make_slack_request(message, webhook_url, retry_count=3, timeout=60):
    json = {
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
        "channel": "#agri-kisan-e-mitra-alerts",
    }
    for _ in range(retry_count):
        try:
            requests.post(webhook_url, json=json, timeout=timeout)
            break
        except TimeoutError:
            continue


def make_discord_request(message, webhook_url, retry_count=3, timeout=60):
    json = {
        "content": message,
    }
    for _ in range(retry_count):
        try:
            requests.post(webhook_url, json=json, timeout=timeout)
            break
        except TimeoutError:
            continue


slack_webhook_url = os.environ.get("SLACK_WEBHOOK_URL", None)
discord_webhook_url = os.environ.get("DISCORD_WEBHOOK_URL", None)
base_path = os.environ.get("BASE_PATH", "./")
log_file_pattern = "./data/api_logs/get_bot_response_{yesterday}.json"
monitor_limit = 100

yesterday = (datetime.now() - timedelta(days=1)).strftime("%Y-%m-%d")
api_log_filename = os.path.join(base_path, log_file_pattern.format(yesterday=yesterday))

if os.path.exists(api_log_filename):
    with open(api_log_filename, "r") as file:
        try:
            log_data = []
            for line in file:
                log_data.append(json.loads(line))
            request_count = len(log_data)

            user_count = len(set([entry["user_id"] for entry in log_data]))
            session_count = len(set([entry["session_id"] for entry in log_data]))
            query_intents = [entry["query_intent"] for entry in log_data]
            counter = Counter(query_intents)
            top_5_intents = "".join(
                [
                    f"\n{i+1}. {intent[0]}"
                    for i, intent in enumerate(counter.most_common(5))
                ]
            )
            if request_count < monitor_limit:
                prefix = "Warning!"
            else:
                prefix = "All good!"

            pmfby_queries = counter.get("PMFBY FAQ", 0)
            kcc_queries = counter.get("KCC FAQ", 0)
            other_queries = (
                counter.get("Invalid", 0)
                + counter.get("convo_starter", 0)
                + counter.get("convo_progress", 0)
                + counter.get("convo_ender", 0)
            )
            pmkisan_queries = (
                len(query_intents) - pmfby_queries - kcc_queries - other_queries
            )
            scheme_counts = f"PM Kisan Queries: {pmkisan_queries}\nPMFBY Queries: {pmfby_queries}\nKCC Queries: {kcc_queries}\nOther (Invalid and Conversational) Queries: {other_queries}"

            message = f"{prefix}\n{request_count} requests were received on {yesterday} from {user_count} users in {session_count} sessions.\n\nThe query frequencies are as follows:\n{scheme_counts}\n\nThe most frequent query intents for the day were: {top_5_intents}"
            make_slack_request(message, slack_webhook_url)
            make_discord_request(message, discord_webhook_url)
        except json.JSONDecodeError:
            make_slack_request(
                f"Error: {api_log_filename} is not a valid JSON file.",
                slack_webhook_url,
            )
            make_discord_request(
                f"Error: {api_log_filename} is not a valid JSON file.",
                discord_webhook_url,
            )
else:
    make_slack_request(f"No log file found for {yesterday}.", slack_webhook_url)
    make_discord_request(f"No log file found for {yesterday}.", discord_webhook_url)
