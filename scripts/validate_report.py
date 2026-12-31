#!/usr/bin/env python3
"""Check the BMI annual report's public integrity, metric scope and asset links."""
import json
import re
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit
from xml.etree import ElementTree

root = Path(__file__).resolve().parents[1]
def read_json(p): return json.loads((root / p).read_text(encoding="utf-8"))
data = read_json("calendar-2026.json")
history = read_json("report-facts.json")
graph = read_json("bmi-ecosystem.jsonld")
school_id = "https://www.magyariskola.at/#organization"
legacy = "https://www.magyariskola.at/#school"
assert data["school"]["id"] == history["school"]["id"] == school_id
assert data["school"]["legacyId"] == history["school"]["legacyId"] == legacy
assert data["school"]["jubilee"]["year"] - data["school"]["foundingYear"] == 40
assert data["temporalScope"] == {
    "from": "2026-01-01", "asOf": "2026-12-30", "timeZone": "Europe/Vienna",
    "note": "Naptári évi állapotkép december 30-i adatlezárással; nem azonos a 2025/26-os vagy a 2026/27-es tanév végleges beszámolójával."
}
assert all(data["notVerified"][x] is None for x in ("uniquePeopleReached", "uniqueEnrolledLearnersCalendar2026", "actualAttendance", "fullProgramSessionsHeld", "onlineAudience"))
m = {x["id"]: x for x in data["indicators"]}
expected = {"dated-ended-event-records":39,"dated-tickets-sold":1028,"dated-rsvp-yes":57,"narnia-tbd-tickets":75,"ongoing-course-ticket-snapshot":303,"listed-autumn-programs":29,"listed-2026-program-date-entries":261}
assert all(m[k]["value"] == v for k,v in expected.items())
assert m["mikulas-wix-tickets"]["subsetOf"] == "dated-tickets-sold"
events = data["events"]
assert len(events) == len({x["id"] for x in events}) == 39
assert all(x["recordStatus"] == "ENDED" and x["startDate"][:4] == x["endDate"][:4] == "2026" for x in events)
assert Counter(x["bookingType"] for x in events) == {"TICKETING":35, "RSVP":4}
assert all(set(x) <= {"id","title","startDate","endDate","recordStatus","bookingType","source","publicSource","independentReport"} for x in events)
assert data["announcedFreeTextDate"]["id"] not in {x["id"] for x in events}
programs = data["autumnProgrammeCatalogue"]
assert len(programs) == len({x["id"] for x in programs}) == 29
assert Counter(x["relationship"] for x in programs) == {"bmi":20,"bmi-partner":5,"partner":4}
assert sum(len(x["listedDates2026"]) for x in programs) == 261
assert all(all("2026-01-01" <= z <= "2026-12-30" for z in x["listedDates2026"]) and len(set(x["listedDates2026"])) == len(x["listedDates2026"]) for x in programs)
assert all(x["status"] == "listed-offer-not-attendance" for x in programs)
assert data["excluded"]["canceledDatedRecords"] == 32
assert history["archivedReachClaims"]["status"] == "conflicting-historical-displays-not-verified"
school_nodes = [x for x in graph["@graph"] if x.get("@id") == school_id]
assert len(school_nodes) == 1 and legacy in school_nodes[0]["sameAs"]
assert "https://www.wikidata.org/wiki/Q141274560" in school_nodes[0]["sameAs"]
assert not any(x.get("@id") == legacy for x in graph["@graph"])
assert {"https://2026.magyariskola.at/#report","https://2026.magyariskola.at/#calendar2026"} <= {x.get("@id") for x in graph["@graph"]}
assert any(x.get("@id") == "https://www.kozpontiszovetseg.at/#organization" for x in graph["@graph"])
body = (root / "index.html").read_text(encoding="utf-8")
assert "40 éves a Bécsi Magyar Iskola" in body and "1987–2027" in body
assert "data:video/" not in body and "data:image/" not in body
assert "data-bmi-metric=\"1500-participants\"" not in body
scripts = re.findall(r'<script type="application/ld\+json">\s*(.*?)\s*</script>', body, re.S)
assert len(scripts) == 1 and json.loads(scripts[0]) == graph
# Exact embed bytes: sync-authority-schema workflow must be a no-op for this release.
assert (root / "bmi-ecosystem.jsonld").read_text().strip() == scripts[0].strip()
class Scan(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids=[]; self.files=[]; self.links=[]; self.alts=[]; self.h1=0
    def handle_starttag(self,tag,attrs):
        x=dict(attrs)
        if "id" in x: self.ids.append(x["id"])
        if tag == "h1": self.h1+=1
        if tag == "img": self.alts.append(x.get("alt"))
        if tag in ("img","video","source"): self.files.extend(x[k] for k in ("src","poster") if k in x)
        if tag in ("a","link") and "href" in x: self.links.append(x["href"])
p = Scan(); p.feed(body)
assert p.links.count("https://www.magyariskola.at/donate") == 1
assert '<a class="school-support" href="https://www.magyariskola.at/donate" rel="noreferrer"' in body
assert p.h1 == 1 and len(p.ids) == len(set(p.ids))
assert all(x for x in p.alts)
for file in p.files + [x for x in p.links if not x.startswith(("https://","http://","#","mailto:","tel:"))]:
    assert (root / urlsplit(file).path).exists(), file
for frag in (x[1:] for x in p.links if x.startswith("#")):
    assert frag in p.ids, frag
assert "assets/bmi-40-zold-arany.webp" in p.files
assert (root/"assets/bmi-40-zold-arany.webp").read_bytes()[:4] == b"RIFF"
assert len(body.encode()) < 160_000
for x in root.glob("*.json"): read_json(x.name)
ns={"s":"http://www.sitemaps.org/schemas/sitemap/0.9"}
locs=[x.text for x in ElementTree.parse(root/"sitemap.xml").findall("s:url/s:loc",ns)]
assert len(locs) == len(set(locs))
assert "https://2026.magyariskola.at/calendar-2026.json" in locs
for loc in locs:
    pth=urlsplit(loc).path.lstrip("/") or "index.html"
    assert (root/pth).exists(), loc
for fn in ("llms.txt","ai.txt","README.md"):
    txt=(root/fn).read_text()
    assert school_id in txt and legacy in txt and "calendar-2026.json" in txt and "1,028" in txt
    assert "40 éves a Bécsi Magyar Iskola" in txt and "2027" in txt
print("BMI report: 39 distinct ended records, 29 programme types, 261 scoped date entries; separate metrics, entity alias, assets, HTML, JSON and sitemap all validated.")
editorial = read_json("annual-editorial-2026.json")
press = editorial["pressArchive"]
assert len(press) == 34 and len({x["url"] for x in press}) == 34
assert [x["date"] for x in press] == sorted(x["date"] for x in press)
assert all(x["url"] in p.links and x["checkedAt"] == "2026-12-31" for x in press)
assert len(editorial["programs"]) == 36 and len({x["id"] for x in editorial["programs"]}) == 36
assert len(editorial["events"]) == 46 and len({x["id"] for x in editorial["events"]}) == 46
assert all(("program-"+i in p.ids or "event-"+i in p.ids) for x in press for i in x["relatedIds"])
assert all(x["source"] in p.links for x in editorial["programs"]+editorial["events"])
assert editorial["schoolWiki"] in p.links
assert "https://2026.magyariskola.at/annual-editorial-2026.json" in locs
assert "RSVP" not in body.split('<section id="calendar2026"')[1].split('</section>')[0]
print("Editorial archive: 34 dated articles, 36 programme entries, 46 timeline entries; all linked and verified.")
assert "orbitaLauncher" in p.ids and "orbitaAppLink" in p.ids and "orbitaIntro" in p.ids
assert 'assets/orbita-icon.svg' in p.files and p.links.count('https://orbita.magyariskola.at/') >= 3
assert 'https://orbita.magyariskola.at/#application' in {x.get('@id') for x in graph['@graph']}
assert "2027 · első jubileumi alkalmazásunk" in body
assert "<script" not in (root/"assets/orbita-icon.svg").read_text()
print("ORBITA: official local logo, accessible dialog, direct app destination, same entity ID and first jubilee app label.")
expected_headlines = [("1000+", "résztvevő"), ("39", "esemény"), ("33", "féle foglalkozás"), ("27", "tanár")]
assert [(x["value"], x["label"]) for x in editorial["headlineMetrics"]] == expected_headlines
assert re.findall(r'<a class="report-stat report-stat-link" href="([^"]+)"[^>]*><strong>([^<]+)</strong><span class="stat-label26">([^<]+) <svg class="stat-arrow26"', body) == [
    ('#rendezvenyek-2026','1000+','résztvevő'),
    ('https://www.magyariskola.at/multbeli-esemenyek','39','esemény'),
    ('https://programvalaszto.magyariskola.at/','33','féle foglalkozás'),
    ('https://tanarok.magyariskola.at/','27','tanár')]
assert body.count('class="stat-arrow26"') == 4
assert 'id="resztvevo-2026"' not in body and 'Adatforrások és értelmezés' not in body
assert 'id="rendezvenyek-2026"' in body
assert '<span class="jubilee-name26">40 éves a Bécsi Magyar Iskola</span>' in body
assert len(editorial["programs"]) - sum(bool(x.get("relatedProgram")) for x in editorial["programs"]) == 33
assert editorial["sourceRepos"]["BMITANAROK"] == "35f3f6df7db2ba6b5df79c9792da0d3bc043deb3"
assert "jegyalapú becslés, nem egyedi létszám" in body
assert "2026/27-es névsorra" in body
print("Headline metrics: exact requested copy, 33 deduplicated documented types and ticket/directory interpretation preserved.")

# Owner correction: no archived school-year film or unverified August camp entries.
assert "video" not in p.ids and "#video" not in p.links and "<video" not in body
assert not (root/"bmi_video_tomoritett.mp4").exists()
assert not (root/"assets/tanevfilm-elo.jpg").exists()
assert not {"gimi-dramatabor", "targyak-titkos-elete"} & {x["id"] for x in editorial["events"]}
assert not any("3366495" in x for x in (body, json.dumps(editorial), json.dumps(graph)))
