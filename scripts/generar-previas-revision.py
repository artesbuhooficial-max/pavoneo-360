"""Genera las tarjetas de los paneles de revisión que figuran en el directorio."""

import json
import re
from html import escape
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
ARTISTS = ROOT / "data" / "artistas"
SHARE_DIR = ROOT / "artistas" / "compartir-revision"
SITE = "https://pavoneo360.com"
REVIEW_PATH = "artistas/revision-postproduccion.html"
IMAGE = f"{SITE}/images/social/og-revision-postproduccion.jpg"


def review_description(artist):
    songs = artist.get("songReviews") or []
    if len(songs) == 1 and songs[0].get("songName"):
        song = songs[0]
        media = song.get("audio") or song.get("video") or {}
        active = next(
            (version for version in media.get("versions", [])
             if version["id"] == media.get("activeVersionId")),
            {},
        )
        return " · ".join(filter(None, (song["songName"], active.get("version"))))
    if artist.get("takeReview"):
        return "Revisa las tomas y cuéntanos cuáles te interesan."
    return "Consulta el material de revisión y deja tus notas."


def share_page(slug, title, description):
    url = f"{SITE}/artistas/compartir-revision/{slug}.html"
    target = f"../revision-postproduccion.html?id={slug}"
    title = escape(title)
    description = escape(description)
    return f"""<!DOCTYPE html>
<!-- Generado por scripts/generar-previas-revision.py -->
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:locale" content="es_ES">
<meta property="og:site_name" content="Pavoneo 360º · Artes Búho">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{description}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{IMAGE}">
<meta property="og:image:type" content="image/jpeg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="Pavoneo 360º y el equipo de Artes Búho en el estudio">
</head>
<body>
<p><a id="revision" href="{target}">Abrir la revisión de postproducción</a></p>
<script>location.replace(document.getElementById('revision').href);</script>
</body>
</html>
"""


def main():
    manifest = json.loads((ARTISTS / "index.json").read_text(encoding="utf-8"))
    SHARE_DIR.mkdir(parents=True, exist_ok=True)
    for entry in manifest["artistas"]:
        slug = entry["id"]
        if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", slug):
            continue
        review_url = f"{REVIEW_PATH}?id={slug}"
        if not any(doc.get("url") == review_url for doc in entry.get("documentos", [])):
            continue
        artist = json.loads((ARTISTS / f"{slug}.json").read_text(encoding="utf-8"))
        title = f"{artist.get('displayName') or entry['nombre']} · Revisión de postproducción"
        page = share_page(slug, title, review_description(artist))
        (SHARE_DIR / f"{slug}.html").write_text(page, encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
