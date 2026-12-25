#!/usr/bin/env python3
"""Construit et valide tous les guides statiques du dépôt."""

from __future__ import annotations

import argparse
import html
import json
import re
import shutil
import subprocess
import tempfile
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
SITES = ROOT / "sites"
SHARED = ROOT / "shared"
TEMPLATES = SHARED / "templates"
LANGS = ("fr", "en")


def escape(value: object) -> str:
    return html.escape(str(value), quote=True)


def read_template(name: str) -> str:
    return (TEMPLATES / name).read_text(encoding="utf-8")


def render(name: str, values: dict[str, object]) -> str:
    result = read_template(name)
    for key, value in values.items():
        result = result.replace("{{" + key + "}}", str(value))
    unresolved = re.findall(r"\{\{[a-zA-Z][^{}]*\}\}", result)
    if unresolved:
        raise ValueError(f"Placeholders non résolus dans {name}: {unresolved}")
    return result


def site_url(config: dict) -> str:
    return config["baseUrl"].rstrip("/") + config["urlPath"]


def render_playlist(config: dict, lang: str, end: bool = False) -> str:
    playlist = config["playlist"]
    texts = playlist[lang]
    description = texts["footerDescription" if end else "programmeDescription"]
    return render(
        "playlist.html",
        {
            "end_class": " pl-end" if end else "",
            "title": escape(texts["title"]),
            "description": escape(description),
            "aria_label": escape(texts["ariaLabel"]),
            "spotify_url": escape(playlist["spotifyUrl"]),
            "deezer_url": escape(playlist["deezerUrl"]),
        },
    )


def replace_playlists(content: str, config: dict) -> str:
    pattern = re.compile(r"\{\{playlist:(fr|en)(:end)?\}\}")

    def replace(match: re.Match) -> str:
        return render_playlist(config, match.group(1), bool(match.group(2)))

    result = pattern.sub(replace, content)
    if "{{playlist:" in result:
        raise ValueError(f"Playlist non résolue pour {config['name']}")
    return result


def render_hero(config: dict) -> str:
    hero = config["hero"]
    image = hero["image"]
    values: dict[str, object] = {
        "image_src": escape(image["src"]),
        "image_srcset": escape(image["srcset"]),
        "image_sizes": escape(image["sizes"]),
        "image_width": escape(image["width"]),
        "image_height": escape(image["height"]),
        "image_alt": escape(image["alt"]),
    }
    for lang in LANGS:
        texts = hero[lang]
        values.update(
            {
                f"{lang}_title": escape(texts["title"]),
                f"{lang}_subtitle": escape(texts["subtitle"]),
                f"{lang}_with": texts["withHtml"],
                f"{lang}_ticket_url": escape(texts["ticketUrl"]),
                f"{lang}_ticket_label": escape(texts["ticketLabel"]),
            }
        )
    return render("hero.html", values)


def render_nav(config: dict) -> str:
    values: dict[str, object] = {
        "strip_label": escape(config["js"]["tracking"]["stripLabel"]["fr"])
    }
    for lang in LANGS:
        links = []
        for item in config["nav"][lang]:
            hide = ' class="hide-salle"' if item.get("hideSalle") else ""
            links.append(
                f'      <a href="{escape(item["href"])}" '
                f'data-targets="{escape(item["targets"])}"{hide}>'
                f'{escape(item["label"])}</a>'
            )
        values[f"{lang}_links"] = "\n".join(links)
    return render("nav.html", values)


def render_dates(items: list[dict]) -> str:
    rendered = []
    for item in items:
        parts = ["        <li>"]
        if item.get("datetime"):
            parts.append(
                f'<time datetime="{escape(item["datetime"])}">'
                f'{escape(item["label"])}</time>'
            )
        parts.append(f'<span class="place">{escape(item["place"])}</span>')
        parts.extend(f"<span>{escape(line)}</span>" for line in item["lines"])
        parts.append("</li>")
        rendered.append("".join(parts))
    return "\n".join(rendered)


def render_links(items: list[dict]) -> str:
    return "\n".join(
        "        <li>"
        f'<span class="place">{item["placeHtml"]}</span>'
        f'<a href="{escape(item["url"])}" target="_blank" rel="noopener">'
        f'{escape(item["label"])}</a></li>'
        for item in items
    )


def render_footer(config: dict) -> str:
    values: dict[str, object] = {}
    for lang in LANGS:
        footer = config["footer"][lang]
        values.update(
            {
                f"{lang}_playlist": render_playlist(config, lang, end=True),
                f"{lang}_dates_summary": escape(footer["datesSummary"]),
                f"{lang}_dates": render_dates(footer["dates"]),
                f"{lang}_links_summary": escape(footer["linksSummary"]),
                f"{lang}_links": render_links(footer["links"]),
                f"{lang}_colophon": footer["colophonHtml"],
            }
        )
    return render("footer.html", values)


def render_dock(config: dict) -> str:
    ui = config["js"]["ui"]["fr"]
    return render(
        "dock.html",
        {
            "prev_label": escape(ui["prev"]),
            "next_label": escape(ui["next"]),
            "salle_label": escape(ui["off"].removeprefix("☾ ")),
        },
    )


def render_redirect(config: dict) -> str:
    url = site_url(config)
    meta = config["meta"]
    english = meta["en"]
    return render(
        "english-redirect.html",
        {
            "title": escape(english["redirectTitle"]),
            "app_name": escape(config["appNameEn"]),
            "description": escape(english["redirectDescription"]),
            "og_site_name": escape(meta["ogSiteName"]),
            "og_locale": escape(english["locale"]),
            "english_url": escape(url + "en/"),
            "og_title": escape(english["title"]),
            "og_description": escape(english["description"]),
            "og_image": escape(url + english["image"]),
            "og_image_alt": escape(english["imageAlt"]),
            "background": escape(config["themeColor"]),
            "text_color": escape(config["redirectTextColor"]),
            "accent_color": escape(config["redirectAccentColor"]),
        },
    )


def render_manifest(config: dict) -> str:
    source = config["manifest"]
    manifest = {
        "name": source["name"],
        "short_name": source["short_name"],
        "lang": "fr",
    }
    if source.get("id"):
        manifest["id"] = source["id"]
    manifest.update(
        {
            "start_url": "./",
            "scope": "./",
            "display": "standalone",
            "background_color": source["background_color"],
            "theme_color": source["theme_color"],
            "icons": [
                {"src": "icones/icon-192.png", "sizes": "192x192", "type": "image/png", "purpose": "any"},
                {"src": "icones/icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any"},
                {"src": "icones/icon-maskable-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"},
            ],
        }
    )
    return json.dumps(manifest, ensure_ascii=False, indent=2) + "\n"


def render_page(config: dict, site_dir: Path) -> str:
    url = site_url(config)
    meta = config["meta"]
    french = meta["fr"]
    base_css = (SHARED / "css/guide.css").read_text(encoding="utf-8").strip()
    theme_css = (site_dir / "theme.css").read_text(encoding="utf-8").strip()
    styles = base_css + "\n\n/* Thème propre à ce concert. */\n" + theme_css
    if styles.count("{") != styles.count("}"):
        raise ValueError(f"Accolades CSS déséquilibrées pour {config['name']}")
    content = replace_playlists((site_dir / "content.html").read_text(encoding="utf-8"), config)
    js_config = json.dumps(config["js"], ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    common_js = (SHARED / "js/guide.js").read_text(encoding="utf-8").strip()
    return render(
        "page.html",
        {
            "title": escape(config["title"]),
            "description": escape(config["description"]),
            "theme_color": escape(config["themeColor"]),
            "app_name": escape(config["appName"]),
            "site_url": escape(url),
            "og_site_name": escape(meta["ogSiteName"]),
            "og_locale": escape(french["locale"]),
            "og_title": escape(french["title"]),
            "og_description": escape(french["description"]),
            "og_image": escape(url + french["image"]),
            "og_image_alt": escape(french["imageAlt"]),
            "styles": styles,
            "hero": render_hero(config),
            "nav": render_nav(config),
            "content": content,
            "footer": render_footer(config),
            "dock": render_dock(config),
            "js_config": js_config,
            "js": common_js,
        },
    )


class PageInspector(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.ids: list[str] = []
        self.references: list[tuple[str, str]] = []
        self.targets: list[str] = []
        self.scripts: list[str] = []
        self._script: list[str] | None = None

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attributes = dict(attrs)
        if attributes.get("id"):
            self.ids.append(attributes["id"])
        for attribute in ("href", "src"):
            if attributes.get(attribute):
                self.references.append((attribute, attributes[attribute]))
        if attributes.get("srcset"):
            for candidate in attributes["srcset"].split(","):
                self.references.append(("srcset", candidate.strip().split()[0]))
        if attributes.get("data-targets"):
            self.targets.extend(attributes["data-targets"].split())
        if tag == "script" and not attributes.get("src"):
            self._script = []

    def handle_data(self, data: str) -> None:
        if self._script is not None:
            self._script.append(data)

    def handle_endtag(self, tag: str) -> None:
        if tag == "script" and self._script is not None:
            self.scripts.append("".join(self._script))
            self._script = None


def inspect_page(path: Path) -> PageInspector:
    inspector = PageInspector()
    inspector.feed(path.read_text(encoding="utf-8"))
    inspector.close()
    return inspector


def is_external(reference: str) -> bool:
    return reference.startswith(("https://", "http://", "//", "mailto:", "tel:", "data:", "javascript:"))


def validate_html(path: Path, output_root: Path, node: str | None) -> None:
    inspector = inspect_page(path)
    duplicates = sorted({value for value in inspector.ids if inspector.ids.count(value) > 1})
    if duplicates:
        raise ValueError(f"{path}: identifiants dupliqués: {duplicates}")
    ids = set(inspector.ids)
    missing_targets = sorted(set(inspector.targets) - ids)
    if missing_targets:
        raise ValueError(f"{path}: cibles data-targets absentes: {missing_targets}")
    for attribute, reference in inspector.references:
        if not reference or is_external(reference):
            continue
        parsed = urlsplit(reference)
        if parsed.scheme:
            continue
        if parsed.path:
            target = (path.parent / unquote(parsed.path)).resolve()
            try:
                target.relative_to(output_root.resolve())
            except ValueError as error:
                raise ValueError(f"{path}: référence hors du site: {reference}") from error
            if parsed.path.endswith("/") or target.is_dir():
                target = target / "index.html"
            if not target.exists():
                raise ValueError(f"{path}: fichier local absent pour {attribute}={reference}")
        if parsed.fragment and not parsed.path and parsed.fragment not in ids:
            raise ValueError(f"{path}: ancre absente: {reference}")
    if node:
        with tempfile.TemporaryDirectory(prefix="guide-js-") as temporary:
            for index, script in enumerate(inspector.scripts):
                script_path = Path(temporary) / f"script-{index}.js"
                script_path.write_text(script, encoding="utf-8")
                result = subprocess.run(
                    [node, "--check", str(script_path)],
                    capture_output=True,
                    text=True,
                    check=False,
                )
                if result.returncode:
                    raise ValueError(f"{path}: JavaScript invalide: {result.stderr}")


def validate_config(config: dict, site_dir: Path) -> None:
    required = [
        "name", "urlPath", "baseUrl", "title", "description", "themeColor",
        "appName", "appNameEn", "manifest", "meta", "hero", "nav",
        "playlist", "footer", "js",
    ]
    missing = [key for key in required if key not in config]
    if missing:
        raise ValueError(f"{site_dir}: clés absentes dans site.json: {missing}")
    if config["name"] != site_dir.name:
        raise ValueError(f"{site_dir}: name doit correspondre au nom du dossier")
    if not config["urlPath"].startswith("/") or not config["urlPath"].endswith("/"):
        raise ValueError(f"{site_dir}: urlPath doit commencer et finir par /")
    if ".." in Path(config["urlPath"]).parts:
        raise ValueError(f"{site_dir}: urlPath invalide")
    for lang in LANGS:
        for section in ("meta", "hero", "nav", "playlist", "footer"):
            if lang not in config[section]:
                raise ValueError(f"{site_dir}: langue {lang} absente de {section}")
    for key in ("ui", "steps", "tracking", "glossary", "storagePrefix"):
        if key not in config["js"]:
            raise ValueError(f"{site_dir}: js.{key} absent")


def build(output_root: Path, selected: list[str] | None = None) -> None:
    output_root = output_root.resolve()
    if output_root in (Path("/"), ROOT.resolve()):
        raise ValueError("Le dossier de sortie ne peut pas être la racine ou le dépôt")
    configs = []
    for site_dir in sorted(SITES.iterdir()):
        config_path = site_dir / "site.json"
        if not config_path.exists() or site_dir.name.startswith("_"):
            continue
        config = json.loads(config_path.read_text(encoding="utf-8"))
        validate_config(config, site_dir)
        if selected and config["name"] not in selected:
            continue
        configs.append((site_dir, config))
    if not configs:
        raise ValueError("Aucun site à construire")
    paths = [config["urlPath"] for _, config in configs]
    if len(paths) != len(set(paths)):
        raise ValueError("Deux sites utilisent la même urlPath")
    if output_root.exists():
        shutil.rmtree(output_root)
    output_root.mkdir(parents=True)
    node = shutil.which("node")
    if not node:
        print("Avertissement: Node.js absent, syntaxe JavaScript non vérifiée")
    for site_dir, config in configs:
        relative_output = config["urlPath"].strip("/")
        destination = output_root / relative_output if relative_output else output_root
        destination.mkdir(parents=True, exist_ok=True)
        assets = site_dir / "assets"
        if not assets.is_dir():
            raise ValueError(f"{site_dir}: dossier assets absent")
        shutil.copytree(assets, destination, dirs_exist_ok=True)
        (destination / "index.html").write_text(render_page(config, site_dir), encoding="utf-8")
        (destination / "en").mkdir(exist_ok=True)
        (destination / "en/index.html").write_text(render_redirect(config), encoding="utf-8")
        (destination / "manifest.webmanifest").write_text(render_manifest(config), encoding="utf-8")
        json.loads((destination / "manifest.webmanifest").read_text(encoding="utf-8"))
        for html_path in (destination / "index.html", destination / "en/index.html"):
            validate_html(html_path, output_root, node)
        count = sum(1 for path in destination.rglob("*") if path.is_file())
        print(f"OK {config['name']}: {config['urlPath']} ({count} fichiers)")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", default=str(ROOT / "dist"), help="Dossier généré (défaut: dist/)")
    parser.add_argument("--site", action="append", help="Ne construire que ce site; répétable")
    args = parser.parse_args()
    build(Path(args.output), args.site)


if __name__ == "__main__":
    main()
