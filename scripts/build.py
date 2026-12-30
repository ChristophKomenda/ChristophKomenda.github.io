"""Generate a dependency-free static GitHub Pages site."""
from __future__ import annotations
import argparse
import datetime as dt
import html
import json
import os
from pathlib import Path
import shutil
import urllib.request
import urllib.error

ROOT = Path(__file__).resolve().parents[1]
OWNER = "ChristophKomenda"
GITHUB = f"https://github.com/{OWNER}"
BASE = "https://christophkomenda.github.io/"
GROUPS = {"hardware": ("Hardware", "HW"), "network": ("Networking", "NET"), "infrastructure": ("Infrastructure", "INF"), "endpoint": ("Endpoint", "PC"), "bitcoin": ("Bitcoin", "BTC"), "community": ("Community apps", "HA"), "frontend": ("Frontend", "UX")}

def esc(value: object) -> str:
    return html.escape(str(value), quote=True)

def get_api(path: str):
    headers = {"Accept":"application/vnd.github+json","User-Agent":"ChristophKomenda-portal","X-GitHub-Api-Version":"2022-11-28"}
    token = os.environ.get("GITHUB_TOKEN")
    if token: headers["Authorization"] = f"Bearer {token}"
    try:
        with urllib.request.urlopen(urllib.request.Request("https://api.github.com"+path, headers=headers), timeout=12) as res:
            return json.load(res)
    except (OSError, ValueError) as err:
        print(f"Metadata unavailable for {path}: {type(err).__name__}")
        return None

def get_metadata(projects):
    repo_data = get_api(f"/users/{OWNER}/repos?per_page=100&type=owner")
    if not isinstance(repo_data, list):
        return {}, False
    data = {x["name"]: x for x in repo_data if isinstance(x,dict) and "name" in x}
    results = {}
    for p in projects:
        slug = p["slug"]
        repo = data.get(slug)
        if not repo:
            continue
        stars = repo.get("stargazers_count")
        item = {"stars":stars if isinstance(stars,int) and stars>=0 else None}
        rel = get_api(f"/repos/{OWNER}/{slug}/releases/latest")
        if isinstance(rel,dict) and isinstance(rel.get("tag_name"),str):
            item["release"] = rel["tag_name"]
        results[slug] = item
    return results, len(results) == len(projects)

def card(p, metadata):
    slug = p["slug"]
    url = f"{GITHUB}/{slug}"
    group, symbol = GROUPS[p["group"]]
    docs = url + p["docs"]
    meta = metadata.get(slug,{})
    release = meta.get("release") or p.get("release")
    release_html = f'<a class="release" href="{url}/releases" aria-label="Releases for {esc(p["name"])}">{esc(release)}{" · snapshot" if not meta.get("release") else ""}</a>' if release else ""
    stars = meta.get("stars")
    star_html = f'<span aria-label="{stars} GitHub stars">★ {stars}</span>' if isinstance(stars,int) else ""
    hacs = '<a class="hacs" href="'+url+'#readme" title="Installation guide and HACS catalog information">HACS default</a>' if p.get("hacs") else ""
    pypi = '<a class="hacs" href="https://pypi.org/project/python-pironman/">PyPI</a>' if p.get("pypi") else ""
    tags = "".join(f'<span class="tag">{esc(x)}</span>' for x in p["tags"])
    search = " ".join([p["name"], p["desc"], p["type"], group,*p["tags"],slug,"HACS" if p.get("hacs") else ""]).lower()
    return f'''<article class="project" data-group="{p["group"]}" data-hacs="{str(bool(p.get("hacs"))).lower()}" data-search="{esc(search)}">
<div class="project-head"><span class="project-icon" aria-hidden="true">{symbol}</span><span class="type">{esc(p["type"])}</span></div>
<h3><a href="{url}">{esc(p["name"])}</a></h3><p>{esc(p["desc"])}</p><div class="tags">{tags}</div>
<div class="data-row">{hacs}{pypi}{release_html}{star_html}</div>
<div class="project-links"><a class="repo-link" href="{url}">GitHub ↗</a><a href="{esc(docs)}">Get started ↗</a><a href="{url}/discussions">Discussions ↗</a><a href="{url}/releases">Releases ↗</a></div>
</article>'''

def build(online=False):
    projects = json.loads((ROOT/"config/projects.json").read_text())
    assert len({p["slug"] for p in projects}) == len(projects)
    metadata, complete = get_metadata(projects) if online else ({},False)
    n = len(projects); hacs_count = sum(bool(p.get("hacs")) for p in projects)
    # Catalog inclusion is a documented snapshot, separate from release/installation evidence.
    label = ("GitHub data updated "+dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d")+" UTC" if complete else "Catalog snapshot · 2026-12-29")
    filter_items = [("all","All projects"),("hacs","HACS"), *((k,v[0]) for k,v in GROUPS.items())]
    filters = "".join(f'<button class="filter" type="button" data-filter="{k}" aria-pressed="{str(k=="all").lower()}">{esc(v)}</button>' for k,v in filter_items)
    cards = "\n".join(card(p,metadata) for p in projects)
    structured = json.dumps({"@context":"https://schema.org","@type":"WebSite","name":"Christoph Komenda – Open Source Ecosystem","url":BASE,"description":"Local-first open-source tools for smarter hardware, connected networks and reliable infrastructure.","author":{"@type":"Person","name":"Christoph Komenda","url":"https://christophkomenda.de/","sameAs":[GITHUB]}},ensure_ascii=False).replace("<","\\u003c")
    page = f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="theme-color" content="#14342f">
<title>Christoph Komenda · Open Source Ecosystem</title><meta name="description" content="Explore Christoph Komenda's local-first open-source tools for smarter hardware, connected networks, Home Assistant and reliable infrastructure.">
<link rel="canonical" href="{BASE}"><meta property="og:type" content="website"><meta property="og:title" content="Christoph Komenda · Open Source Ecosystem"><meta property="og:description" content="Local-first tools for smarter hardware, connected networks and reliable infrastructure."><meta property="og:url" content="{BASE}"><meta name="twitter:card" content="summary">
<link rel="stylesheet" href="style.css"><link rel="icon" href="data:image/x-icon;base64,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" sizes="any"><script type="application/ld+json">{structured}</script><script defer src="app.js"></script>
</head><body>
<a class="skip" href="#projects">Skip to projects</a>
<header class="header"><div class="wrap header-inner"><a class="brand" href="./" aria-label="Christoph Komenda, portal home"><span class="brand-mark" aria-hidden="true">CK</span><span>Christoph Komenda<small>Open source ecosystem</small></span></a><nav class="nav" aria-label="Main navigation"><a class="nav-projects" href="#projects">Projects</a><a href="#community">Community</a><a href="{GITHUB}">GitHub ↗</a><button type="button" id="theme" class="theme js-only" aria-label="Switch color theme" aria-pressed="false">☾</button></nav></div></header>
<main class="wrap" id="main">
<section class="hero" aria-labelledby="hero-title"><div class="hero-panel"><div class="hero-copy"><p class="eyebrow">Open source · Local-first</p><h1 id="hero-title">Making complex technology <span>simpler, together.</span></h1><p class="lead">Discover tools for smarter hardware, connected networks and reliable infrastructure. Built around real-world problems, designed to work together.</p><div class="buttons"><a class="button primary" href="#projects">Explore projects <span aria-hidden="true">↓</span></a><a class="button secondary" href="https://github.com/sponsors/{OWNER}"><span aria-hidden="true">♡</span> Support my work</a></div></div>
<div class="hero-map" aria-label="Explore the ecosystem"><div class="map-row"><span class="map-dot" aria-hidden="true">01</span><div><strong>Hardware &amp; endpoints</strong><small>Observe what matters</small></div></div><div class="map-row"><span class="map-dot" aria-hidden="true">02</span><div><strong>Networks &amp; infrastructure</strong><small>Understand dependencies</small></div></div><div class="map-row"><span class="map-dot" aria-hidden="true">03</span><div><strong>Home Assistant</strong><small>Connect, automate and respond</small></div></div></div>
</div></section>
<div class="metrics" aria-label="Ecosystem at a glance"><div class="metric"><strong>{n}</strong><span>Projects<br>in this collection</span></div><div class="metric"><strong>{hacs_count}</strong><span>HACS default<br>catalog inclusions</span></div><div class="metric"><strong>1</strong><span>Published<br>Python SDK</span></div></div>
<section id="projects" aria-labelledby="project-title"><div class="section-head"><div><h2 id="project-title">Find your next project.</h2><p>Choose the right tool for your hardware, network or self-hosted setup.</p></div><span class="date-label">{esc(label)}</span></div>
<div class="controls js-only"><label class="sr-only" for="search">Search projects</label><div class="search"><input id="search" type="search" placeholder="Search projects, tools, or platforms…" autocomplete="off"></div></div><div class="filters js-only" role="group" aria-label="Filter projects">{filters}</div>
<p class="result-count js-only" id="result-count" role="status">{n} of {n} projects</p>
<noscript><p class="no-js">All projects are listed below. Search and theme switching require JavaScript.</p></noscript>
<div class="projects" id="project-list">{cards}</div><div class="empty" id="empty" hidden><p>No projects match your search.</p><button class="filter" id="clear-filters" type="button">Clear filters</button></div>
</section>
<section class="community" id="community" aria-labelledby="community-title"><h2 id="community-title">Build with the community.</h2><p>Use the tools, share your experience and help make local-first technology more accessible.</p><div class="community-grid"><article><h3>Get involved</h3><p>Find setup guidance, share ideas and report reproducible bugs in the project repositories.</p><a href="#projects">Choose a project ↗</a></article><article><h3>Explore the integrations</h3><p>Find the current HACS catalog status and the independently maintained Home Assistant apps.</p><a href="{GITHUB}/home-assistant-apps#readme">Distribution overview ↗</a></article><article><h3>Support open source</h3><p>Voluntary sponsorship helps fund hardware testing, documentation and ongoing maintenance.</p><a href="https://github.com/sponsors/{OWNER}">GitHub Sponsors ↗</a></article></div></section>
</main><footer class="foot"><div class="wrap footer-inner"><div><strong>Christoph Komenda</strong> · Independent development &amp; UX/UI<div class="footer-note">Catalog inclusion snapshot: 2026-12-29. A stable integration release does not imply a stable app or new hardware validation. See each project’s installation and release documentation. No analytics or external tracking on this site.</div></div><div class="footer-links"><a href="https://christophkomenda.de/">Portfolio ↗</a><a href="{GITHUB}">GitHub ↗</a><a href="{GITHUB}/ChristophKomenda.github.io/issues">Portal feedback ↗</a></div></div></footer>
</body></html>'''
    out = ROOT/"dist"
    if out.exists(): shutil.rmtree(out)
    shutil.copytree(ROOT/"site",out)
    (out/"index.html").write_text(page,encoding="utf-8")
    (out/"404.html").write_text(f'<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Page not found</title><link rel="stylesheet" href="/style.css"><main class="wrap"><h1>Page not found</h1><p>This page may have moved.</p><a href="/">Return to the project portal →</a></main></html>',encoding="utf-8")
    print(f"Built {n} projects to {out}; GitHub metadata: {'complete' if complete else 'snapshot or partial'}")

if __name__ == "__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--online",action="store_true",help="Fetch public GitHub release/star metadata")
    build(parser.parse_args().online)
