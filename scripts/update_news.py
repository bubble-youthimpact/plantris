# Fetches environmental news from NewsAPI and saves the top 5 articles to news.json.
# Runs in GitHub Actions; the API key comes from the NEWSAPI_KEY repository secret.
import json, os, sys, urllib.parse, urllib.request

QUERY = ('("climate change" OR "global warming" OR environment OR sustainability OR "carbon emissions" '
         'OR "renewable energy" OR "green energy") AND (policy OR science OR initiative OR report OR climate) '
         'NOT ("work environment" OR "business environment")')
DOMAINS = "bbc.com,reuters.com,apnews.com,cnn.com,nytimes.com,nationalgeographic.com"

key = os.environ.get("NEWSAPI_KEY")
if not key:
    sys.exit("NEWSAPI_KEY secret is missing")

url = "https://newsapi.org/v2/everything?" + urllib.parse.urlencode({
    "q": QUERY, "searchIn": "title,description", "language": "en",
    "sortBy": "relevancy", "domains": DOMAINS,
})
req = urllib.request.Request(url, headers={"X-Api-Key": key, "User-Agent": "plantris-news-bot"})
with urllib.request.urlopen(req, timeout=30) as r:
    data = json.load(r)
if data.get("status") != "ok":
    sys.exit("NewsAPI error: " + str(data.get("message")))

out, seen = [], set()
for a in data.get("articles", []):
    title = (a.get("title") or "").strip()
    if not title or title == "[Removed]" or title.lower() in seen:
        continue
    if not a.get("urlToImage") or not a.get("description"):
        continue
    seen.add(title.lower())
    out.append({
        "t": title,
        "d": a["description"].strip(),
        "u": a.get("url"),
        "i": a.get("urlToImage"),
        "s": (a.get("source") or {}).get("name"),
        "p": a.get("publishedAt"),
    })
    if len(out) == 5:
        break

if out:
    with open("news.json", "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print(f"saved {len(out)} articles")
else:
    print("no usable articles, keeping the old news.json")
