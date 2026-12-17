"""Instagram : récupère les 3 dernières publications de @annelandrin.psychopedagogue.

Lancé par .github/workflows/instagram.yml (jamais depuis le navigateur des visiteurs).
- Mode normal : écrit instagram.json et les images insta-auto-<id>.jpg à la racine du site.
- Mode « refresh » : prolonge la clé d'accès Instagram de 60 jours.

La clé (INSTAGRAM_TOKEN) vient des secrets GitHub ; elle n'est jamais écrite dans le site
ni affichée dans le journal.
"""

import io
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

# ✏️ MODIFIABLE : nombre de publications affichées et largeur des images enregistrées.
POST_COUNT = 3
IMAGE_WIDTH = 640

SITE_DIR = Path(__file__).resolve().parents[2]
DATA_FILE = SITE_DIR / "instagram.json"
IMAGE_PREFIX = "insta-auto-"
PROFILE_URL = "https://www.instagram.com/annelandrin.psychopedagogue/"
API_BASE = os.environ.get("IG_API_BASE", "https://graph.instagram.com").rstrip("/")
TOKEN = os.environ.get("IG_TOKEN", "").strip()


class InstagramError(Exception):
    pass


def notice(kind, message):
    """Message lisible dans l'onglet Actions de GitHub (kind : notice, warning ou error)."""
    print(f"::{kind}::{message}" if os.environ.get("GITHUB_ACTIONS") else f"[{kind}] {message}")


def api_get(path, params):
    query = urllib.parse.urlencode({**params, "access_token": TOKEN})
    request = urllib.request.Request(f"{API_BASE}/{path}?{query}", headers={"User-Agent": "site-instagram-feed"})
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            return json.load(response)
    except urllib.error.HTTPError as error:
        # Le message d'erreur d'Instagram ne contient pas la clé ; l'URL, elle, n'est jamais affichée.
        try:
            detail = json.load(error).get("error", {})
            message = f"{detail.get('message', 'erreur inconnue')} (code {detail.get('code', error.code)})"
        except Exception:
            message = f"HTTP {error.code}"
        raise InstagramError(f"Instagram a refusé la demande : {message}") from None
    except (urllib.error.URLError, TimeoutError) as error:
        raise InstagramError(f"Instagram injoignable : {getattr(error, 'reason', error)}") from None


def download(url):
    if not url.startswith("https://") and not API_BASE.startswith("http://127.0.0.1"):
        raise InstagramError("adresse d'image inattendue")
    request = urllib.request.Request(url, headers={"User-Agent": "site-instagram-feed"})
    try:
        with urllib.request.urlopen(request, timeout=60) as response:
            return response.read()
    except (urllib.error.URLError, TimeoutError) as error:
        raise InstagramError(f"image non téléchargée : {getattr(error, 'reason', error)}") from None


def save_image(raw, target):
    """Réduit l'image à IMAGE_WIDTH px de large (JPEG). Sans Pillow, garde l'original."""
    try:
        from PIL import Image
    except ImportError:
        target.write_bytes(raw)
        return None, None
    with Image.open(io.BytesIO(raw)) as image:
        image = image.convert("RGB")
        if image.width > IMAGE_WIDTH:
            image = image.resize((IMAGE_WIDTH, round(image.height * IMAGE_WIDTH / image.width)), Image.LANCZOS)
        image.save(target, "JPEG", quality=82, optimize=True, progressive=True)
        return image.width, image.height


def image_size(path):
    try:
        from PIL import Image
        with Image.open(path) as image:
            return image.width, image.height
    except Exception:
        return None, None


def local_date(timestamp):
    """« 2026-10-15T06:12:00+0000 » → date du jour à Paris, « 2026-10-15 »."""
    moment = datetime.strptime(timestamp, "%Y-%m-%dT%H:%M:%S%z")
    try:
        from zoneinfo import ZoneInfo
        moment = moment.astimezone(ZoneInfo("Europe/Paris"))
    except Exception:
        moment = moment.astimezone(timezone.utc)
    return moment.date().isoformat()


def update_feed():
    data = api_get("me/media", {
        "fields": "id,caption,media_type,media_url,thumbnail_url,permalink,timestamp",
        "limit": POST_COUNT * 2,
    })
    posts, keep, created = [], set(), []
    for item in data.get("data", []):
        media_id = str(item.get("id", ""))
        permalink = item.get("permalink", "")
        # Vidéo ou reel : on affiche l'image de couverture ; sinon l'image (ou la 1re d'un carrousel).
        source = item.get("thumbnail_url") if item.get("media_type") == "VIDEO" else item.get("media_url")
        source = source or item.get("thumbnail_url")
        if not re.fullmatch(r"\d+", media_id) or not source or not permalink.startswith("https://www.instagram.com/"):
            continue
        filename = f"{IMAGE_PREFIX}{media_id}.jpg"
        target = SITE_DIR / filename
        if target.exists():
            width, height = image_size(target)
        else:
            try:
                width, height = save_image(download(source), target)
            except Exception:
                # Pas d'image à moitié enregistrée, ni d'images orphelines de cette tentative.
                for name in [filename, *created]:
                    (SITE_DIR / name).unlink(missing_ok=True)
                raise
            created.append(filename)
        caption = " ".join((item.get("caption") or "").split())
        posts.append({
            "url": permalink,
            "image": filename,
            "width": width or 640,
            "height": height or 800,
            "date": local_date(item["timestamp"]),
            "caption": caption[:300],
        })
        keep.add(filename)
        if len(posts) == POST_COUNT:
            break
    if not posts:
        raise InstagramError("aucune publication avec image n'a été renvoyée")

    for old in SITE_DIR.glob(f"{IMAGE_PREFIX}*.jpg"):
        if old.name not in keep:
            old.unlink()

    content = json.dumps({"profile": PROFILE_URL, "posts": posts}, ensure_ascii=False, indent=2) + "\n"
    if DATA_FILE.exists() and DATA_FILE.read_text(encoding="utf-8") == content:
        notice("notice", "Aucune nouvelle publication.")
    else:
        DATA_FILE.write_text(content, encoding="utf-8")
        notice("notice", f"Publications mises à jour : {', '.join(post['date'] for post in posts)}.")


def refresh_token():
    """Prolonge la clé de 60 jours. La nouvelle clé est écrite dans NEW_TOKEN_FILE si elle a changé."""
    data = api_get("refresh_access_token", {"grant_type": "ig_refresh_token"})
    new_token = data.get("access_token", "")
    if not new_token:
        raise InstagramError("Instagram n'a pas renvoyé de nouvelle clé")
    if os.environ.get("GITHUB_ACTIONS"):
        print(f"::add-mask::{new_token}")
    days = int(data.get("expires_in", 0)) // 86400
    if new_token != TOKEN:
        Path(os.environ["NEW_TOKEN_FILE"]).write_text(new_token, encoding="utf-8")
        notice("notice", f"Nouvelle clé reçue, valable {days} jours.")
    else:
        notice("notice", f"Clé prolongée, valable {days} jours.")


def main():
    if not TOKEN:
        notice("notice", "Le secret INSTAGRAM_TOKEN n'est pas encore enregistré : rien à faire.")
        return 0
    try:
        refresh_token() if sys.argv[1:] == ["refresh"] else update_feed()
        return 0
    except InstagramError as error:
        # En cas de souci, une seule exécution par jour (7 h UTC) échoue franchement :
        # GitHub envoie alors un e-mail, sans en envoyer un toutes les heures.
        loud = sys.argv[1:] == ["refresh"] or os.environ.get("GITHUB_EVENT_NAME") != "schedule" \
            or datetime.now(timezone.utc).hour == 7
        notice("error" if loud else "warning", str(error))
        return 1 if loud else 0


if __name__ == "__main__":
    sys.exit(main())
