"""Instagram : récupère les 3 dernières publications de @annelandrin.psychopedagogue.

Lancé par .github/workflows/instagram.yml (jamais depuis le navigateur des visiteurs).
- Mode normal : écrit instagram.json et les images insta-auto-<id>.jpg à la racine du site.
- Mode « refresh » : chaque semaine, vérifie la clé et la prolonge quand c'est possible.

Deux sortes de clés Meta sont acceptées, reconnues d'après leurs premières lettres :
- « EAA… » : connexion unifiée (seule proposée aux applications Meta créées depuis novembre 2026),
  adressée à graph.facebook.com ;
- « IG… » : ancienne connexion Instagram, adressée à graph.instagram.com, prolongée de 60 jours.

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
# ✏️ MODIFIABLE : version de l'API Meta pour la connexion unifiée (à relever quand Meta annonce sa fin).
GRAPH_VERSION = "v27.0"

ACCOUNT_USERNAME = "annelandrin.psychopedagogue"
PROFILE_URL = f"https://www.instagram.com/{ACCOUNT_USERNAME}/"
MEDIA_FIELDS = "id,caption,media_type,media_url,thumbnail_url,permalink,timestamp"
SITE_DIR = Path(__file__).resolve().parents[2]
DATA_FILE = SITE_DIR / "instagram.json"
IMAGE_PREFIX = "insta-auto-"

RAW_TOKEN = os.environ.get("IG_TOKEN", "")
# Une clé ne contient jamais d'espace, de retour à la ligne ni de guillemets : on retire ceux collés par erreur.
TOKEN = "".join(RAW_TOKEN.split()).strip("\"'«»“”")
UNIFIED = not TOKEN.startswith("IG")
# Les adresses peuvent être remplacées pour les essais locaux (faux serveur Meta).
INSTAGRAM_HOST = os.environ.get("IG_API_BASE", "https://graph.instagram.com").rstrip("/")
FACEBOOK_HOST = os.environ.get("FB_API_BASE", "https://graph.facebook.com").rstrip("/") + "/" + GRAPH_VERSION
API_BASE = FACEBOOK_HOST if UNIFIED else INSTAGRAM_HOST
LOCAL_TEST = API_BASE.startswith("http://127.0.0.1")


class InstagramError(Exception):
    pass


def describe_token():
    """Indice sur la clé enregistrée, sans la révéler : sa longueur et ses 2 premiers caractères."""
    if TOKEN.startswith("EA"):
        kind = "clé de connexion unifiée Meta ; elle est peut-être incomplète, expirée ou révoquée"
    elif TOKEN.startswith("IG"):
        kind = "clé de l'ancienne connexion Instagram ; elle est peut-être incomplète ou expirée"
    else:
        kind = ("ce n'est probablement pas une clé d'accès (identifiant ou clé secrète de l'application ?) : "
                "une clé commence normalement par « EA » ou « IG »")
    return f"La clé enregistrée fait {len(TOKEN)} caractères et commence par « {TOKEN[:2]} » ({kind})."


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
        # Le message d'erreur de Meta ne contient pas la clé ; l'URL, elle, n'est jamais affichée.
        try:
            detail = json.load(error).get("error", {})
            message = f"{detail.get('message', 'erreur inconnue')} (code {detail.get('code', error.code)})"
        except Exception:
            message = f"HTTP {error.code}"
        raise InstagramError(f"Meta a refusé la demande : {message}") from None
    except (urllib.error.URLError, TimeoutError) as error:
        raise InstagramError(f"Meta injoignable : {getattr(error, 'reason', error)}") from None


def download(url):
    if not url.startswith("https://") and not LOCAL_TEST:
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


def find_account():
    """Connexion unifiée : identifiant du compte Instagram relié à la clé."""
    accounts = api_get("me/assigned_instagram_accounts", {"fields": "id,username"}).get("data", [])
    accounts = [account for account in accounts if re.fullmatch(r"\d+", str(account.get("id", "")))]
    for account in accounts:
        if str(account.get("username", "")).lower() == ACCOUNT_USERNAME:
            return str(account["id"])
    if len(accounts) == 1 and not accounts[0].get("username"):
        return str(accounts[0]["id"])
    names = ", ".join(str(account.get("username", "?")) for account in accounts) or "aucun"
    raise InstagramError(f"le compte {ACCOUNT_USERNAME} n'est pas relié à cette clé (comptes trouvés : {names})")


def list_media():
    params = {"fields": MEDIA_FIELDS, "limit": POST_COUNT * 2}
    if not UNIFIED:
        return api_get("me/media", params)
    path = f"{find_account()}/media"
    try:
        return api_get(path, params)
    except InstagramError as error:
        if "(code 100)" not in str(error):
            raise
        # Si Meta refuse un champ (le texte des publications, par exemple), on réessaie sans lui.
        notice("warning", f"Texte des publications indisponible ({error}) : images seules.")
        return api_get(path, {**params, "fields": MEDIA_FIELDS.replace("caption,", "")})


def update_feed():
    data = list_media()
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
    """Vérification hebdomadaire de la clé.

    Connexion unifiée : la clé ne se prolonge pas ici (sa durée est fixée dans la configuration Meta) ;
    on vérifie seulement qu'elle fonctionne encore, pour être prévenu par e-mail sinon.
    Ancienne connexion Instagram : prolongation de 60 jours ; la nouvelle clé est écrite dans
    NEW_TOKEN_FILE si elle a changé.
    """
    if UNIFIED:
        find_account()
        notice("notice", "Clé de connexion unifiée valide. Sa durée de validité est celle choisie dans la configuration Meta.")
        return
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
    if TOKEN != RAW_TOKEN.strip():
        notice("warning", "Des espaces, retours à la ligne ou guillemets avaient été collés avec la clé : ils ont été ignorés.")
    try:
        refresh_token() if sys.argv[1:] == ["refresh"] else update_feed()
        return 0
    except InstagramError as error:
        if "(code 190)" in str(error):
            error = InstagramError(f"{error} — {describe_token()}")
        # En cas de souci, une seule exécution par jour (7 h UTC) échoue franchement :
        # GitHub envoie alors un e-mail, sans en envoyer un toutes les heures.
        loud = sys.argv[1:] == ["refresh"] or os.environ.get("GITHUB_EVENT_NAME") != "schedule" \
            or datetime.now(timezone.utc).hour == 7
        notice("error" if loud else "warning", str(error))
        return 1 if loud else 0


if __name__ == "__main__":
    sys.exit(main())
