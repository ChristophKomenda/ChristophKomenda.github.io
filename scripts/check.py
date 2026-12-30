from html.parser import HTMLParser
from pathlib import Path
import json

root = Path(__file__).resolve().parents[1]
class Check(HTMLParser):
    def __init__(self):
        super().__init__()
        self.cards=0; self.links=[]; self.ids=set()
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if tag=="article" and a.get("class")=="project": self.cards+=1
        if tag=="a" and "href" in a: self.links.append(a["href"])
        if "id" in a:
            assert a["id"] not in self.ids, f"Duplicate ID {a['id']}"
            self.ids.add(a["id"])
c=Check()
c.feed((root/"dist/index.html").read_text())
projects=json.loads((root/"config/projects.json").read_text())
assert c.cards==len(projects)==12
for p in projects:
    base="https://github.com/ChristophKomenda/"+p["slug"]
    assert base in c.links and base+"/discussions" in c.links
for link in c.links:
    if link.startswith("#"): assert link[1:] in c.ids, link
for f in ["style.css","app.js","robots.txt","sitemap.xml","404.html",".nojekyll"]:
    assert (root/"dist"/f).is_file()
print("Validated 12 project cards, repository and community links, internal anchors and static assets.")
