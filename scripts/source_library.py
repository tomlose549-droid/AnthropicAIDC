"""从采用明细和历史测算引用生成信源索引及逐份归档记录。"""
import csv
import hashlib
import json
import re
import sys
from html import escape, unescape
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit, urlunsplit
from xml.etree import ElementTree
from zipfile import ZipFile

from cluster_parameters import WORKBOOK_NAME, load_parameters, source_id

URLS = re.compile(r"https?://[^\s<>\"'\u3000-\u9fff（）【】、，；。]+")
PUBLIC_REPO = "https://github.com/tomlose549-droid/AnthropicAIDC"


def clean_url(url):
    url = unescape(url.strip()).rstrip(".,;")
    while url.endswith(")") and url.count(")") > url.count("("):
        url = url[:-1]
    return url


def canonical(url):
    parts = urlsplit(clean_url(url))
    if parts.scheme not in ("https", "http") or not parts.hostname or "." not in parts.hostname:
        return ""
    return urlunsplit(("https", parts.netloc.lower(), parts.path.rstrip("/") or "/", parts.query, ""))


def read_rows(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def json_file(path):
    return json.loads(path.read_text(encoding="utf-8"))


def write_file(path, content):
    if not path.is_file() or path.read_text(encoding="utf-8") != content:
        path.write_text(content, encoding="utf-8", newline="\n")


class ReportLinks(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []
        self.href = ""
        self.title = []

    def handle_starttag(self, tag, attrs):
        if tag == "a":
            self.href = dict(attrs).get("href", "")
            self.title = []

    def handle_data(self, data):
        if self.href:
            self.title.append(data)

    def handle_endtag(self, tag):
        if tag == "a" and self.href:
            self.links.append((self.href, "".join(self.title).strip()))
            self.href = ""


def workbook_links(path):
    """只盘点 OOXML 外部链接，保留工作表和单元格位置。"""
    ns = {"s": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
    relid = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id"
    with ZipFile(path) as book:
        entries = set(book.namelist())
        rels = {e.get("Id"): e.get("Target") for e in ElementTree.fromstring(book.read("xl/_rels/workbook.xml.rels"))}
        shared = []
        if "xl/sharedStrings.xml" in entries:
            shared = ["".join(e.itertext()) for e in ElementTree.fromstring(book.read("xl/sharedStrings.xml"))]
        for sheet in ElementTree.fromstring(book.read("xl/workbook.xml")).findall(".//s:sheet", ns):
            target = rels[sheet.get(relid)]
            name = target.lstrip("/") if target.startswith("/") else "xl/" + target
            cells = ElementTree.fromstring(book.read(name))
            folder, basename = name.rsplit("/", 1)
            link_file = f"{folder}/_rels/{basename}.rels"
            if link_file in entries:
                links = {e.get("Id"): e.get("Target") for e in ElementTree.fromstring(book.read(link_file))
                         if e.get("Type", "").endswith("/hyperlink")}
                for link in cells.findall(".//s:hyperlink", ns):
                    url = links.get(link.get(relid))
                    if url:
                        yield url, f'{sheet.get("name")}!{link.get("ref")}'
            for cell in cells.findall(".//s:c", ns):
                value = cell.findtext("s:v", default="", namespaces=ns)
                if cell.get("t") == "s" and value:
                    value = shared[int(value)]
                content = value + " " + "".join(cell.itertext())
                for url in URLS.findall(content):
                    yield url, f'{sheet.get("name")}!{cell.get("r")}'


class Library:
    def __init__(self, root):
        self.root = root
        self.base = root / "研究底稿"
        self.evidence = self.base / "信源与采用依据"
        self.output = root / "docs/sources"
        self.manifest = json_file(self.output / "archive.json")
        self.records = {}
        self.aliases = {}

    def add(self, url, *, id_="", title="", publisher="", dates="", location="", use="", datum="", state=""):
        url = clean_url(url)
        key = canonical(url)
        if not key or urlsplit(key).netloc == "tomlose549-droid.github.io":
            return None
        if key not in self.records:
            digest = hashlib.sha256(key.encode()).hexdigest()[:12]
            self.records[key] = {"id": self.manifest["ids"].get(key, id_ or "SRC-" + digest),
                                 "title": title, "publisher": publisher, "url": url,
                                 "dates": [], "locations": [], "uses": [], "data": [], "states": [],
                                 "aliases": [], "urls": [], "quotes": [], "archive": {}, "support": [], "gaps": []}
        row = self.records[key]
        if not row["title"] or (title and row["title"] == row["url"]):
            row["title"] = title
        if not row["publisher"]:
            row["publisher"] = publisher
        for field, item in (("dates", dates), ("locations", location), ("uses", use), ("data", datum),
                            ("states", state), ("aliases", id_), ("urls", url)):
            if item and item not in row[field]:
                row[field].append(item)
        if id_:
            self.aliases[id_] = row
        return row

    def evidence_sources(self):
        excerpts = json_file(self.evidence / "原文摘录/采用批次引文.json")
        for r in read_rows(self.evidence / "信源索引.csv"):
            if r["信源ID"].startswith("PWR-") and r["信源ID"] not in excerpts:
                continue
            self.add(r["URL"], id_=r["信源ID"], title=r["标题"], publisher=r["发布方"],
                     dates=r["日期"], location=r["原文定位"])
        for key, source in excerpts.items():
            row = self.aliases[key]
            if source["url"] not in row["urls"]:
                row["urls"].append(source["url"])
            if source.get("location") and source["location"] not in row["locations"]:
                row["locations"].append(source["location"])
            row["quotes"].extend(p["text"] for p in source["passages"])
        h200 = json_file(self.evidence / "H200折算/规格与批次映射.json")
        popup = json_file(self.evidence / "浮框资料索引.json")
        specs = {r["id"]: r for r in h200["specs"]}
        for key, source in {**specs, **h200["refs"]}.items():
            metadata = popup.get(key, {})
            row = self.add(source["url"], id_=key, title=source["title"],
                           publisher=metadata.get("publisher", source["title"].split(" · ")[0]),
                           dates=metadata.get("date_detail",metadata.get("month", "")), use="H200 折算与远期试算",
                           location=source.get("location", ""),
                           datum=source.get("note", ""), state="已进入模型或试算说明")
            row["quotes"].append(source["quote"])
            if key in specs:
                row["data"].append(f'{source["name"]} · 项目采用 {source["tflops"]:,} TFLOPS/颗 · {source["precision"]}')
            alternate = metadata.get("url")
            if alternate and alternate not in row["urls"]:
                row["urls"].append(alternate)
                self.add(alternate, title=metadata["label"], publisher=metadata["publisher"],
                         dates=metadata.get("month", ""), use=f'浮框主来源，关联 {row["id"]}',
                         datum="原始会议或公告入口。数字与摘录参见关联信源条目。", state="已引用")
        _, power_sources = load_parameters(self.evidence / WORKBOOK_NAME)
        archive_metadata = {extra.get("id_"): extra for extra in self.manifest["additional"]}
        for code, source in power_sources.items():
            key = source_id(code)
            name = archive_metadata.get(key, {}).get("title", f'{source["发布方"]} · {code}')
            self.add(source["原文 URL"], id_=key, title=name,
                     publisher=source["发布方"], dates=source["发布时间"], datum=source["可复核内容"],
                     use="芯片与集群功耗折算", state="已引用")
        for filename, state in (("逐年采用明细.csv", "已进入年度模型"), ("待核与排除.csv", "待核或排除")):
            for row in read_rows(self.evidence / filename):
                for key in row["信源ID"].split():
                    source = self.aliases.get(key)
                    if source is None:
                        raise ValueError(f"底稿引用了未登记的信源 {key}")
                    use = (f'{row["年末"]} 年 · {row["批次"]} · 中档采用 {row["采用值"]} {row["单位"]}。'
                           + row["采用与去重理由"] if "年末" in row else row["对象"])
                    if use not in source["uses"]:
                        source["uses"].append(use)
                    if state not in source["states"]:
                        source["states"].append(state)

    def claim_sources(self):
        files = ("05_展示原型/dist/claims.csv", "06_年度实绩/实绩证据.csv")
        for file in files:
            for row in read_rows(self.base / file):
                title = row.get("项目或协议") or row["对象"]
                amount = " ".join(row.get(k, "") for k in ("数量限定", "原文数值", "单位")).strip()
                scope = row.get("观察期或时点") or row.get("观察期或目标期", "")
                status = row.get("事实状态") or row.get("裁定状态", "")
                note = row.get("限制与去重说明") or row.get("原文核查与年度处理", "")
                location = row.get("原文定位", "")
                record = self.add(row["一手来源"], title=title, publisher=row.get("发布方", ""),
                                  dates=row.get("披露日期", ""), location=location,
                                  use=f'{row["证据ID"]} · {title}', datum=" · ".join(
                                      x for x in (status, f'{row["指标"]} {amount}'.strip(), scope, note) if x),
                                  state="已引用")
                if row.get("补注来源") and record:
                    for url in URLS.findall(row["补注来源"]):
                        self.add(url, use=f'{row["证据ID"]} · {title} · 补注', datum=row.get("校核补注", ""),
                                 state="已引用")

    def build(self, report):
        self.evidence_sources()
        self.claim_sources()
        alternate_urls = {url: row["url"] for row in self.records.values() for url in row["urls"]
                          if canonical(url) not in self.records}
        parser = ReportLinks()
        parser.feed(report)
        for url, title in parser.links:
            prefix = PUBLIC_REPO + "/blob/main/"
            if url.startswith(prefix):
                relative = unquote(urlsplit(url[len(prefix):]).path)
                if (self.root / relative).is_file():
                    row = self.add(url, title=Path(relative).name, publisher="本项目",
                                   use="GitHub Pages 展示页", state="已引用")
                    row["archive"] = {"kind": "项目原件", "path": relative}
                    continue
            self.add(alternate_urls.get(url, url), title=title, use="GitHub Pages 展示页", state="已引用")
        for rel in ("05_展示原型/第五步校核记录.md", "06_年度实绩/第六步校核意见.md",
                    "05_展示原型/dist/index.html"):
            for url in URLS.findall((self.base / rel).read_text(encoding="utf-8")):
                if "github.com/tomlose549-droid/AnthropicAIDC" not in url:
                    self.add(url, use=rel, state="底稿引用")
        for path in sorted((self.base / "01_历史测算").glob("Anthropic*.xlsx")):
            for url, _ in workbook_links(path):
                self.add(url, use="历史测算引用", state="历史引用待核")
        for extra in self.manifest["additional"]:
            item = {k: v for k, v in extra.items() if k not in ("archive", "quote")}
            row = self.add(**item)
            if "archive" in extra:
                row["archive"] = extra["archive"]
            if extra.get("quote"):
                row["quotes"].append(extra["quote"])
        audit = json_file(self.output / "field_audit.json")
        popup = json_file(self.evidence / "浮框资料索引.json")
        history = self.output / "history.json"
        previous_records = json_file(history) if history.is_file() else {}
        for key, label in popup.items():
            if label.get("support") and key in self.aliases:
                row = self.aliases[key]
                if label["support"] not in row["support"]:
                    row["support"].append(label["support"])
        for topic in audit["topics"]:
            for key in topic.get("gap_sources", topic["sources"]):
                row = self.aliases[key]
                note = f'{topic["name"]} · {topic["gap"]}'
                if note not in row["gaps"]:
                    row["gaps"].append(note)
        for key, row in self.records.items():
            row["archive"].update(self.manifest["copies"].get(key, {}))
            row["registered"] = previous_records.get(key, {}).get("registered", self.manifest["inventory_date"])
            if not row["title"]:
                path = urlsplit(row["url"]).path.rstrip("/").split("/")[-1]
                row["title"] = "原标题待核 · " + (path or urlsplit(row["url"]).hostname)
            row["states"] = [state for state in row["states"]
                             if state != "历史引用待核" or len(row["states"]) == 1]
            if not row["states"]:
                row["states"].append("登记待核")
        for key, previous in previous_records.items():
            if previous["archive"].get("path", "").startswith("研究底稿/01_基线/"):
                (self.output / "records" / f'{previous["id"]}.md').unlink(missing_ok=True)
                continue
            if key not in self.records:
                self.records[key] = previous
        write_file(history, json.dumps(self.records, ensure_ascii=False, indent=2) + "\n")
        records = sorted(self.records.values(), key=lambda row: (row["states"] == ["历史引用待核"], row["id"]))
        stable_ids = {canonical(row["url"]): row["id"] for row in records}
        self.manifest["ids"] = dict(sorted(stable_ids.items()))
        write_file(self.output / "archive.json", json.dumps(self.manifest, ensure_ascii=False, indent=2) + "\n")
        from source_library_view import render_library
        render_library(self.output, records, self.manifest["inventory_date"], audit,
                       {key: row["id"] for key, row in self.aliases.items()})


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[1]
    Library(root).build((root / "docs/index.html").read_text(encoding="utf-8"))
