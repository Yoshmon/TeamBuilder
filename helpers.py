from functools import wraps
import requests
from flask import redirect, request, session
def login_required(f):
    @wraps(f)
    def inner_function(*args, **kwargs):
        if 'user' not in session:
            return redirect('/')
        return f(*args, **kwargs)
    return inner_function

def create_pokepaste(team_text: str, title: str = "") -> str:
    url = "https://pokepast.es/create"
    data = {
        "title": title,
        "paste": team_text
    }
    response = requests.post(url, data=data, allow_redirects=False)
    if response.status_code in (302, 303):  # Redirect indicates success
        paste_url = response.headers.get("Location")
        if paste_url:
            return paste_url
    raise Exception(f"Failed to create PokéPaste (status {response.status_code})")

# Usage example:
pokepaste_team = """Pikachu @ Light Ball
Ability: Static
EVs: 252 Atk / 4 SpD / 252 Spe
Jolly Nature
- Volt Tackle
- Iron Tail
- Substitute
- Encore
"""
print(create_pokepaste(pokepaste_team, title="My Pikachu Set"))