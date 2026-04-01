def search_games(query, games):
    query = query.lower().strip()
    return [g for g in games if query in g["name"].lower()]