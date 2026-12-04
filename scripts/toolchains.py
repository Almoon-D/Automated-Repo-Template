"""The newest stable release of each language or runtime, read live, never from memory.

Usage::

    make toolchains              # every language this repository pins: pinned vs newest
    make toolchains L="node go"  # the newest of each named language, before adopting it

Names come from ``scripts/toolchains.toml``; any other endoflife.date product name works
too. Versions are read from endoflife.date (its API, then its GitHub mirror when a network
policy blocks the API) or from the npm registry, so the answer never goes stale with the
template. A source that cannot be read is reported as such: nothing is guessed.
"""

import argparse
import datetime as dt
import json
import re
import sys
import tomllib
import urllib.error
import urllib.request
from collections.abc import Callable, Iterable, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml

ROOT = Path(__file__).resolve().parents[1]
CATALOG = Path(__file__).with_suffix(".toml")
API_URL = "https://endoflife.date/api/v1/products/{product}"
MIRROR_URL = (
    "https://raw.githubusercontent.com/endoflife-date/endoflife.date/master/products/{product}.md"
)
NPM_URL = "https://registry.npmjs.org/{package}/latest"
TIMEOUT_S = 20

Fetch = Callable[[str], str]


class SourceError(Exception):
    """No source answered for a language."""


@dataclass(frozen=True)
class Release:
    cycle: str
    released: dt.date | None
    lts: bool
    eol: dt.date | None
    latest: str | None


@dataclass(frozen=True)
class Newest:
    stable: Release
    lts: Release | None
    source: str


def fetch(url: str) -> str:
    request = urllib.request.Request(url, headers={"User-Agent": "repo-toolchains"})
    with urllib.request.urlopen(request, timeout=TIMEOUT_S) as response:
        body: bytes = response.read()
    return body.decode("utf-8")


def _date(value: object) -> dt.date | None:
    if isinstance(value, dt.date):
        return value
    if isinstance(value, str):
        try:
            return dt.date.fromisoformat(value)
        except ValueError:
            return None
    return None


def _flag(value: object, today: dt.date) -> bool:
    """endoflife.date writes LTS as a boolean or as the date it starts."""
    when = _date(value)
    return when <= today if when else value is True


def parse_api(body: str, today: dt.date) -> list[Release]:
    releases = json.loads(body)["result"]["releases"]
    return [
        Release(
            cycle=str(r["name"]),
            released=_date(r.get("releaseDate")),
            lts=bool(r.get("isLts")) and _flag(r.get("ltsFrom") or True, today),
            eol=_date(r.get("eolFrom")),
            latest=(r.get("latest") or {}).get("name"),
        )
        for r in releases
    ]


def parse_mirror(body: str, today: dt.date) -> list[Release]:
    parts = body.split("---", 2)
    if len(parts) < 3:
        raise ValueError("no front matter")
    front: dict[str, Any] = yaml.safe_load(parts[1])
    return [
        Release(
            cycle=str(r["releaseCycle"]),
            released=_date(r.get("releaseDate")),
            lts=_flag(r.get("lts"), today),
            eol=_date(r.get("eol")),
            latest=str(r["latest"]) if r.get("latest") is not None else None,
        )
        for r in front.get("releases") or []
    ]


def newest(releases: Iterable[Release], today: dt.date) -> tuple[Release, Release | None]:
    """The newest released cycle, and the newest LTS one when the language has LTS."""
    out = sorted(
        (r for r in releases if r.latest and r.released and r.released <= today),
        key=lambda r: r.released or dt.date.min,
        reverse=True,
    )
    if not out:
        raise ValueError("no released cycle")
    return out[0], next((r for r in out if r.lts), None)


def resolve(entry: dict[str, Any], fetcher: Fetch, today: dt.date) -> Newest:
    """Read the newest release from the first source that answers."""
    errors: list[str] = []
    if package := entry.get("npm"):
        url = NPM_URL.format(package=package)
        try:
            version = str(json.loads(fetcher(url))["version"])
        except (OSError, ValueError, KeyError) as exc:
            raise SourceError(f"{url}: {exc}") from exc
        release = Release(version.rsplit(".", 1)[0], None, False, None, version)
        return Newest(release, None, "npm")
    product = entry["product"]
    sources: list[tuple[str, str, Callable[[str, dt.date], list[Release]]]] = [
        ("endoflife.date", API_URL.format(product=product), parse_api),
        ("endoflife.date mirror", MIRROR_URL.format(product=product), parse_mirror),
    ]
    for name, url, parse in sources:
        try:
            stable, lts = newest(parse(fetcher(url), today), today)
        except (OSError, ValueError, KeyError, TypeError, yaml.YAMLError) as exc:
            errors.append(f"{url}: {exc}")
            continue
        return Newest(stable, lts, name)
    raise SourceError("; ".join(errors))


def load_catalog(path: Path = CATALOG) -> dict[str, dict[str, Any]]:
    with path.open("rb") as handle:
        return tomllib.load(handle)


def lookup(name: str, catalog: dict[str, dict[str, Any]]) -> tuple[str, dict[str, Any]]:
    key = name.strip().lower()
    for language, entry in catalog.items():
        if key == language or key in entry.get("aliases", []):
            return language, entry
    return key, {"product": key}


def pinned(entry: dict[str, Any], root: Path) -> str | None:
    pin, pattern = entry.get("pin"), entry.get("pattern")
    if not pin or not pattern or not (root / pin).is_file():
        return None
    match = re.search(pattern, (root / pin).read_text(encoding="utf-8"))
    return match.group(1) if match else ""


def status(pin: str, found: Newest) -> str:
    def on(release: Release | None) -> bool:
        return release is not None and (pin == release.cycle or pin.startswith(release.cycle + "."))

    if not pin:
        return "pin unreadable"
    if on(found.stable):
        return "newest"
    if on(found.lts):
        return "newest LTS"
    return "behind"


def detect(catalog: dict[str, dict[str, Any]], root: Path) -> list[tuple[str, str]]:
    """Every catalogued language whose pin file exists here, with the pinned version."""
    found = []
    for language, entry in catalog.items():
        pin = pinned(entry, root)
        if pin is not None:
            found.append((language, pin))
    return found


def _describe(release: Release) -> str:
    facts = [f"cycle {release.cycle}"]
    if release.lts:
        facts.append("LTS")
    if release.released:
        facts.append(f"released {release.released}")
    if release.eol:
        facts.append(f"supported until {release.eol}")
    return f"{release.latest} ({', '.join(facts)})"


def main(
    argv: Sequence[str] | None = None,
    fetcher: Fetch = fetch,
    root: Path = ROOT,
    today: dt.date | None = None,
) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    parser.add_argument("languages", nargs="*", help="names to look up; none = detect")
    args = parser.parse_args(argv)
    day = today or dt.datetime.now(dt.UTC).date()
    catalog = load_catalog()

    if args.languages:
        wanted = [(*lookup(n, catalog), None) for n in args.languages]
    else:
        wanted = [(lang, catalog[lang], pin) for lang, pin in detect(catalog, root)]
        if not wanted:
            print('No pinned language found. Name some: make toolchains L="python node"')
            return 0

    failed = False
    for language, entry, pin in wanted:
        try:
            found = resolve(entry, fetcher, day)
        except SourceError as exc:
            failed = True
            hint = "" if language in catalog else " Is it an endoflife.date product name?"
            print(f"{language}: UNREACHABLE, nothing guessed.{hint} {exc}")
            continue
        line = f"{language}: newest {_describe(found.stable)}"
        if found.lts and found.lts.cycle != found.stable.cycle:
            line += f"; newest LTS {_describe(found.lts)}"
        if pin is not None:
            line += f"; pinned {pin or '?'} in {entry['pin']} → {status(pin, found)}"
        elif entry.get("pin"):
            line += f"; pin it in {entry['pin']}, Dependabot ecosystem {entry['dependabot']}"
        print(f"{line} [{found.source}]")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
