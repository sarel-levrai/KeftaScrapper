import webbrowser
import requests
from bs4 import BeautifulSoup

from loader import load_games
from search import search_games



def load_keywords(file):
    with open(file, "r", encoding="utf-8") as f:
        return [l.strip().lower() for l in f if l.strip()]


def fix_url(url):
    if url.startswith("//"):
        return "https:" + url
    if url.startswith("/"):
        return "https://steamrip.com" + url
    return url



def extract_links(url):
    headers = {"User-Agent": "Mozilla/5.0"}
    res = requests.get(url, headers=headers)

    soup = BeautifulSoup(res.text, "html.parser")

    return [
        {
            "text": a.get_text(strip=True),
            "url": fix_url(a["href"])
        }
        for a in soup.find_all("a", href=True)
    ]



def filter_links(links, keywords):
    return [
        l for l in links
        if any(k in l["url"].lower() or k in l["text"].lower() for k in keywords)
    ]



games = load_games("games.txt")
keywords = load_keywords("keywords.txt")

print(f"{len(games)} games loaded")



while True:
    print("\n=== KeftaScrapper CLI ===")

    query = input("Search (ENTER = all / q = leave): ").strip()

    if query.lower() == "q":
        break

    results = search_games(query, games) if query else games

    if not results:
        print("[-] No Result")
        continue

    for i, g in enumerate(results[:10]):
        print(f"{i+1}. {g['name']}")

    choice = input("Select Game: ").strip()

    if choice.isdigit():
        idx = int(choice) - 1

        if 0 <= idx < len(results):
            game = results[idx]

            print("\nScrapping Links..")

            links = extract_links(game["url"])
            filtered = filter_links(links, keywords)

            if not filtered:
                print("No Link found")
                continue

            for i, l in enumerate(filtered):
                print(f"{i+1}. {l['text']} -> {l['url']}")

            open_choice = input("\nSelect Link to open :").strip()

            if open_choice.isdigit():
                link = filtered[int(open_choice) - 1]["url"]

                print("\nLoading..")
                webbrowser.open(link)