# fetch-tweets

Fetch tweets from X/Twitter using [Venice AI](https://venice.ai)'s Grok X Search. Zero dependencies, just Python 3 and a Venice API key.

Grok has native access to X/Twitter's full post index, so this works where scraping, Nitter, and oEmbed all fail.

## Setup

1. Get a Venice API key at [venice.ai/settings/api](https://venice.ai/settings/api) (requires a Venice account)
2. Clone this repo:

```bash
git clone https://github.com/lorenzovenice/fetch-tweets.git
cd fetch-tweets
```

3. Add your key:

```bash
cp .env.example .env
# Edit .env and paste your key
```

Or export it directly:

```bash
export VENICE_API_KEY=your-key-here
```

## Usage

### Fetch a specific tweet

```bash
python fetch_tweet.py https://x.com/elonmusk/status/123456789
```

Returns the full tweet text, author, date, engagement stats, and any quoted/replied tweets.

### Search for tweets

```bash
python fetch_tweet.py "AI safety regulation 2026"
python fetch_tweet.py --search "Venice AI"
```

Returns the top 5 most engaged recent posts matching your query.

### Fetch a full thread

```bash
python fetch_tweet.py --thread https://x.com/user/status/123456789
```

Returns every tweet in the thread in order.

### JSON output

```bash
python fetch_tweet.py --json https://x.com/user/status/123456789
```

Wraps the result in a JSON object with query metadata.

### Use a different model

```bash
python fetch_tweet.py --model grok-4-20 https://x.com/user/status/123456789
```

Any Venice model with X Search support works. Current options: `grok-4-3`, `grok-4-20`, `grok-4-20-multi-agent`.

## How it works

Venice AI provides access to Grok models with native X/Twitter search (`enable_x_search`). This script sends your query to Grok through the Venice API, and Grok searches X's full post index to find and return the content.

No scraping. No authentication with X. No rate limit games. Just an API call.

## Cost

Venice API usage is based on your plan. The X Search feature adds ~$0.01 per search on top of normal inference costs. If you have DIEM staked, your daily credits cover this.

## License

MIT
