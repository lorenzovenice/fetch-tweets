#!/usr/bin/env python3
"""
Fetch tweets from X/Twitter using Venice AI's Grok X Search.

Usage:
    python fetch_tweet.py <tweet_url_or_search_query>
    python fetch_tweet.py https://x.com/elonmusk/status/123456789
    python fetch_tweet.py "latest tweets about AI safety"
    python fetch_tweet.py --search "Venice AI announcements"
    python fetch_tweet.py --thread https://x.com/user/status/123456789

Requires a Venice API key. Get one at https://venice.ai/settings/api
"""

import argparse
import json
import os
import re
import sys
import urllib.request
import urllib.error

VENICE_API_URL = "https://api.venice.ai/api/v1/chat/completions"
DEFAULT_MODEL = "grok-4-3"

TWEET_URL_PATTERN = re.compile(
    r"https?://(?:x\.com|twitter\.com)/(\w+)/status/(\d+)"
)


def get_api_key():
    key = os.environ.get("VENICE_API_KEY")
    if not key:
        env_path = os.path.join(os.path.dirname(__file__), ".env")
        if os.path.exists(env_path):
            with open(env_path) as f:
                for line in f:
                    line = line.strip()
                    if line.startswith("VENICE_API_KEY="):
                        key = line.split("=", 1)[1].strip().strip("\"'")
                        break
    if not key:
        print("Error: VENICE_API_KEY not found.", file=sys.stderr)
        print("Set it as an environment variable or add it to a .env file.", file=sys.stderr)
        print("Get your key at https://venice.ai/settings/api", file=sys.stderr)
        sys.exit(1)
    return key


def call_venice(prompt: str, api_key: str, model: str = DEFAULT_MODEL) -> str:
    payload = json.dumps({
        "model": model,
        "messages": [{"role": "user", "content": prompt}],
        "venice_parameters": {
            "enable_x_search": True,
            "include_venice_system_prompt": False,
        },
        "max_completion_tokens": 3000,
    }).encode()

    req = urllib.request.Request(
        VENICE_API_URL,
        data=payload,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
    )

    try:
        with urllib.request.urlopen(req) as resp:
            data = json.loads(resp.read())
            return data["choices"][0]["message"]["content"]
    except urllib.error.HTTPError as e:
        body = e.read().decode()
        print(f"Venice API error ({e.code}): {body}", file=sys.stderr)
        sys.exit(1)


def fetch_tweet(url: str, api_key: str, model: str) -> str:
    prompt = (
        f"Find and return the full text of this tweet: {url}\n\n"
        "Return the exact tweet text verbatim, the author's display name and @handle, "
        "date posted, engagement stats (likes, reposts, replies, views), "
        "and if it quotes or replies to another tweet, include that tweet's full text too."
    )
    return call_venice(prompt, api_key, model)


def fetch_thread(url: str, api_key: str, model: str) -> str:
    prompt = (
        f"Find the full thread starting from this tweet: {url}\n\n"
        "Return every tweet in the thread in chronological order. "
        "For each tweet include: the full text verbatim, date, and engagement stats."
    )
    return call_venice(prompt, api_key, model)


def search_tweets(query: str, api_key: str, model: str) -> str:
    prompt = (
        f"Search X/Twitter for recent tweets about: {query}\n\n"
        "Return the top 5 most engaged posts. For each include: "
        "author @handle, full tweet text, date, likes, reposts, and any media descriptions."
    )
    return call_venice(prompt, api_key, model)


def main():
    parser = argparse.ArgumentParser(
        description="Fetch tweets from X/Twitter using Venice AI's Grok X Search.",
        epilog="Get your Venice API key at https://venice.ai/settings/api",
    )
    parser.add_argument(
        "query",
        help="A tweet URL (x.com or twitter.com) or a search query",
    )
    parser.add_argument(
        "--search", action="store_true",
        help="Force search mode (even if query looks like a URL)",
    )
    parser.add_argument(
        "--thread", action="store_true",
        help="Fetch the full thread from a tweet URL",
    )
    parser.add_argument(
        "--model", default=DEFAULT_MODEL,
        help=f"Venice model to use (default: {DEFAULT_MODEL})",
    )
    parser.add_argument(
        "--json", action="store_true", dest="json_output",
        help="Wrap output in a JSON object with metadata",
    )
    args = parser.parse_args()

    api_key = get_api_key()
    is_url = bool(TWEET_URL_PATTERN.search(args.query))

    if args.search:
        result = search_tweets(args.query, api_key, args.model)
    elif args.thread and is_url:
        result = fetch_thread(args.query, api_key, args.model)
    elif is_url:
        result = fetch_tweet(args.query, api_key, args.model)
    else:
        result = search_tweets(args.query, api_key, args.model)

    if args.json_output:
        output = {
            "query": args.query,
            "mode": "thread" if args.thread else ("search" if args.search or not is_url else "fetch"),
            "model": args.model,
            "result": result,
        }
        print(json.dumps(output, indent=2))
    else:
        print(result)


if __name__ == "__main__":
    main()
