import tkinter as tk
from tkinter import scrolledtext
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
    res = requests.get(url, headers=headers, timeout=10)

    soup = BeautifulSoup(res.text, "html.parser")

    links = []
    for a in soup.find_all("a", href=True):
        text = a.get_text(strip=True)
        href = fix_url(a["href"])

        links.append({
            "text": text,
            "url": href
        })

    return links



def filter_links(links, keywords):
    keywords = [k.lower() for k in keywords]

    filtered = []
    for l in links:
        url = l["url"].lower()
        text = l["text"].lower()

        if any(k in url or k in text for k in keywords):
            filtered.append(l)

    return filtered


games = load_games("games.txt")
keywords = load_keywords("keywords.txt")


current_results = []
selected_game = None
current_links = []


root = tk.Tk()
root.title("Sarel's KeftaScrapper GUI")
root.geometry("520x520")
root.resizable(False, False)


def log(msg):
    log_box.insert(tk.END, msg + "\n")
    log_box.see(tk.END)


search_var = tk.StringVar()

def on_search(event=None):
    global current_results

    query = search_var.get().strip()

    current_results = search_games(query, games) if query else games

    game_list.delete(0, tk.END)

    for g in current_results[:50]:
        game_list.insert(tk.END, g["name"])

    log(f"{len(current_results)} games")


def select_game(event=None):
    global selected_game

    sel = game_list.curselection()
    if not sel:
        return

    selected_game = current_results[sel[0]]
    log(f"Selected: {selected_game['name']}")


def fetch_links():
    global current_links

    if not selected_game:
        log("No game selected")
        return

    log("Scrapping links...")

    links = extract_links(selected_game["url"])
    current_links = filter_links(links, keywords)

    link_list.delete(0, tk.END)

    if not current_links:
        log("No link found")
        return

    for l in current_links:
        link_list.insert(tk.END, f"{l['text']} -> {l['url']}")

    log(f"{len(current_links)} links found")


def open_link():
    sel = link_list.curselection()
    if not sel:
        return

    link = current_links[sel[0]]["url"]

    log("Opening link...")
    webbrowser.open(link)


# ---------- UI ----------
search_entry = tk.Entry(root, textvariable=search_var)
search_entry.pack(fill="x", padx=10, pady=5)
search_entry.bind("<KeyRelease>", on_search)


game_list = tk.Listbox(root, height=10)
game_list.pack(fill="both", padx=10)
game_list.bind("<<ListboxSelect>>", select_game)


tk.Button(root, text="Fetch Links", command=fetch_links).pack(pady=3)
tk.Button(root, text="Open Link", command=open_link).pack(pady=3)


link_list = tk.Listbox(root, height=10)
link_list.pack(fill="both", padx=10, pady=5)


log_box = scrolledtext.ScrolledText(root, height=6)
log_box.pack(fill="both", padx=10, pady=5)

log("Ready")

root.mainloop()