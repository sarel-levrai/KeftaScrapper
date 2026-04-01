def load_games(file_path):
    games = []
    buffer = []

    with open(file_path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()

            if not line:
                continue

            # détecte une URL
            if line.startswith("http"):
                if buffer:
                    name = " ".join(buffer).strip()
                    games.append({
                        "name": name,
                        "url": line
                    })
                    buffer = []
            else:
                buffer.append(line)

    return games