"""渲染可离线打开的 HTML 索引及逐份来源记录。"""
from collections import Counter
from html import escape
from pathlib import Path
from urllib.parse import quote


BASE = "https://github.com/tomlose549-droid/AnthropicAIDC/blob/main/"
STYLE = """
* { box-sizing:border-box }
body { margin:0;background:#eef4f2;color:#163843;font:16px/1.65 system-ui,"Microsoft YaHei",sans-serif }
header { background:#123940;color:white;padding:24px 0 32px;border-bottom:4px solid #5bb9a0 }
header a { color:#d6f5e9 }
.wrap { width:min(calc(100% - 28px),1120px);margin:auto }
h1 { font-size:clamp(28px,5vw,42px);line-height:1.18;margin:.35em 0 }
h2 { font-size:1.1rem;margin:.1em 0 .3em }
h2, .meta, p { overflow-wrap:anywhere }
a { color:#12695d;text-underline-offset:3px;overflow-wrap:anywhere }
main { padding:16px 0 40px }
form { display:flex;gap:.65rem;align-items:end;flex-wrap:wrap;background:white;border:1px solid #cbd8d8;border-radius:8px;padding:14px }
label { display:grid;gap:.18rem }
label:first-child { flex:1;min-width:min(300px,100%) }
input,select { font:inherit;padding:.3em .5em;border:1px solid #9bb5b5;border-radius:4px;background:white;color:inherit;max-width:100% }
a:focus-visible,summary:focus-visible,input:focus-visible,select:focus-visible { outline:2px solid #12695d;outline-offset:3px }
article { background:white;border:1px solid #cbd8d8;border-radius:8px;padding:12px 15px;margin:9px 0;scroll-margin-top:.8rem }
article:target, article:has(>span:target) { border:2px solid #218677 }
.meta { color:#445f65;font-size:.91rem }
.actions { display:flex;flex-wrap:wrap;gap:.8rem;margin:.4em 0 }
summary { cursor:pointer;color:#12695d }
blockquote { border-left:3px solid #75a398;margin:.35rem 0 0;padding-left:.7rem;overflow-wrap:anywhere }
li { overflow-wrap:anywhere }
footer { margin-top:24px;color:#445f65 }
#field-audit { background:white;border:1px solid #cbd8d8;border-radius:8px;padding:12px 15px;margin-bottom:12px }
.audit-topic { margin-top:1rem;border-top:1px solid #d0deda;padding-top:.5rem }
.audit-topic :is(h3,p) { margin:.32rem 0 }
"""


def link(title, url):
    return f'<a href="{escape(url, quote=True)}">{escape(title)}</a>'


def clipped_quotes(quotes):
    remaining = 25
    for text in dict.fromkeys(quotes):
        words = text.split()
        if not words or remaining <= 0:
            continue
        yield " ".join(words[:remaining]) + (" …" if len(words) > remaining else "")
        remaining -= len(words)


def archive_kind(row):
    return row["archive"].get("kind", "出处与短摘")


def list_items(title, items):
    if not items:
        return ""
    return f'<h3>{title}</h3><ul>' + "".join(f'<li>{escape(item)}</li>' for item in items) + '</ul>'


def render_library(folder, records, as_of, audit, record_ids):
    from source_library import write_file

    cards = []
    kind_counts = Counter(archive_kind(row) for row in records)
    (folder / "records").mkdir(parents=True, exist_ok=True)
    for row in records:
        archive = row["archive"]
        kind = archive_kind(row)
        publisher = row["publisher"] or "发布方待核"
        dates = " · ".join(row["dates"]) or "发布时间待核"
        quotes = list(clipped_quotes(row["quotes"]))
        archive_path = archive.get("path", "")
        if archive_path and not (folder.parent.parent / archive_path).is_file():
            raise FileNotFoundError(archive_path)
        urls = list(dict.fromkeys((row["url"], *row["urls"])))
        if archive_path.startswith("docs/sources/"):
            archive_url = quote(archive_path.removeprefix("docs/sources/"))
        elif archive_path:
            archive_url = BASE + quote(archive_path)
        else:
            archive_url = ""
        caption = f'{publisher} · {dates} · {kind}'
        record_path = f'records/{quote(row["id"], safe="")}.md'
        actions = [link("原文", row["url"]), link("归档记录", record_path)]
        if archive_url:
            actions.append(link("归档文件", archive_url))
        if kind == "项目原件":
            actions.append(f'<a class="local-copy" hidden href="../../{quote(archive_path)}">本地原件</a>')
        primary = row["data"][:1]
        details = '<p>原始网址 ' + link(row["url"], row["url"]) + '</p>'
        details += list_items("信源支持", row.get("support", []))
        details += list_items("关键数据与口径", row["data"])
        details += list_items("待补证据", row.get("gaps", []))
        details += list_items("原文与底稿定位", row["locations"])
        details += list_items("引用位置", row["uses"])
        if quotes:
            details += '<h3>引用短摘</h3>' + "".join(f'<blockquote>{escape(q)}</blockquote>' for q in quotes)
        if len(urls) > 1:
            details += '<h3>其他入口</h3><ul>' + "".join(f'<li>{link(url,url)}</li>' for url in urls[1:]) + '</ul>'
        if archive.get("note"):
            details += '<p>' + escape(archive["note"]) + '</p>'
        if archive.get("license"):
            details += '<p>' + link("公开归档许可", archive["license"]) + '</p>'
        if archive.get("captured") or archive.get("version"):
            details += '<p>' + escape(" · ".join(archive[k] for k in ("captured", "version") if archive.get(k))) + '</p>'
        versions = archive.get("previous", [])
        for version in versions:
            snapshot = version["path"]
            if not (folder.parent.parent / snapshot).is_file():
                raise FileNotFoundError(snapshot)
            relative = quote(snapshot.removeprefix("docs/sources/"))
            details += '<p>' + link("历史版本 " + version["captured"], relative) + '</p>'
        details = details or '<p>此条仅登记底稿链接。原文定位及采用数据待核。</p>'
        aliases = "、".join(dict.fromkeys([row["id"], *row["aliases"]]))
        alternate_ids = "".join(f'<span id="{escape(alias, quote=True)}"></span>'
                                for alias in row["aliases"] if alias != row["id"])
        status = "、".join(row["states"])
        cards.append(
            f'<article id="{escape(row["id"])}" data-kind="{escape(kind)}" data-status="{escape(status)}">'
            + alternate_ids +
            f'<h2>{escape(row["title"])}</h2><div class="meta">{escape(caption)}</div>'
            f'<div class="meta">{escape(aliases)} · {escape(status)}</div>'
            f'<div class="actions">{" ".join(actions)}</div>'
            + (f'<p>{escape(primary[0])}</p>' if primary else "")
            + f'<details><summary>数据、定位和引用记录</summary>{details}</details></article>')
        archived = []
        if archive_path:
            archived.append(f'- 文件位置 `{archive_path}`')
        if archive.get("captured"):
            archived.append(f'- 归档时间 {archive["captured"]}')
        if archive.get("version"):
            archived.append(f'- 文件版本 {archive["version"]}')
        if archive.get("license"):
            archived.append(f'- 公开许可 <{archive["license"]}>')
        if archive.get("note"):
            archived.append(f'- 归档说明 {archive["note"]}')
        for version in versions:
            archived.append(f'- 历史版本 {version["captured"]} · `{version["path"]}`')
        md = [f'# {row["title"]}', "", f'- 信源 ID {aliases}', f'- 发布方 {publisher}',
              f'- 日期 {dates}', f'- 原文 <{row["url"]}>', f'- 归档状态 {kind}',
              f'- 盘点登记日期 {row.get("registered", as_of)}', f'- 项目使用 {status}', *archived]
        for title, items in (("信源支持", row.get("support", [])), ("关键数据与口径", row["data"]),
                             ("待补证据", row.get("gaps", [])), ("原文与底稿定位", row["locations"]),
                             ("引用位置", row["uses"]), ("其他入口", [f'<{u}>' for u in urls[1:]])):
            if items:
                md.extend(["", "## " + title, "", *["- " + item for item in items]])
        if quotes:
            md.extend(["", "## 引用短摘", "", *["> " + q for q in quotes]])
        write_file(folder / "records" / (row["id"] + ".md"), "\n".join(md) + "\n")
    options = "".join(f'<option value="{escape(k)}">{escape(k)}（{n}）</option>'
                      for k, n in kind_counts.items())
    audit_rows = []
    for topic in audit["topics"]:
        links = " · ".join(link(key, "#" + quote(record_ids[key])) for key in topic["sources"])
        audit_rows.append(f'<section class="audit-topic"><h3>{escape(topic["name"])}</h3>'
                          f'<p><strong>已证实</strong> · {escape(topic["finding"])}</p>'
                          f'<p><strong>仍缺</strong> · {escape(topic["gap"])}</p>'
                          f'<p><strong>更新条件</strong> · {escape(topic["trigger"])}</p><p>{links}</p></section>')
    page = f"""<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>信源资料索引 · AnthropicAIDC</title><style>{STYLE}</style></head>
<body><header><div class="wrap"><a href="../index.html">返回 AnthropicAIDC</a><h1>信源资料索引</h1>
<p>查找原始资料、关键数据、引用位置和项目取值依据。盘点日期 {escape(as_of)}。</p></div></header>
<main class="wrap">
<details id="field-audit"><summary>标题缺项与不确定性核查 · {escape(audit["as_of"])}</summary>
{"".join(audit_rows)}</details>
<form id="filters"><label>搜索资料、关键词或信源 ID <input id="query" type="search" autocomplete="off"></label>
<label>归档状态 <select id="kind"><option value="">全部</option>{options}</select></label>
<label>项目使用 <select id="status"><option value="">全部</option><option value="待核">含待核</option>
<option value="已引用">已引用</option><option value="已进入年度模型">已进入年度模型</option></select></label></form>
<p id="results" role="status">{len(records)} 条记录</p>
{"".join(cards)}
<footer>归档记录保留原始网址和版本信息。引用数据、模型取值和待核线索分别标注。</footer></main>
<script>
const records = [...document.querySelectorAll('article')].map(el => [el,el.textContent.toLowerCase()]);
const field = name => document.getElementById(name);
function filter() {{
  const terms = field('query').value.trim().toLowerCase().split(/\\s+/).filter(Boolean);
  let count = 0;
  for (const [record, text] of records) {{
    record.hidden = !terms.every(term => text.includes(term)) ||
      (field('kind').value !== '' && record.dataset.kind !== field('kind').value) ||
      !record.dataset.status.includes(field('status').value);
    if (!record.hidden) count++;
  }}
  field('results').textContent = count ? count + ' 条记录' : '没有匹配记录';
}}
field('filters').addEventListener('submit', e => e.preventDefault());
field('filters').addEventListener('input',filter);
if (location.protocol === 'file:') {{
  for (const link of document.querySelectorAll('.local-copy')) link.hidden = false;
}}
</script></body></html>
"""
    write_file(folder / "index.html", page)
    states = ", ".join(f"{key}={value}" for key, value in kind_counts.items())
    print(f"资料归档 {len(records)} 条 · {states}")
