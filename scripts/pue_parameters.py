"""集中管理可扩展PUE参数、批次整站输入和IT换算。"""
import json
from decimal import Decimal
from pathlib import Path
from html import escape
from urllib.parse import quote
import csv

PATH = Path(__file__).resolve().parents[1] / '研究底稿/信源与采用依据/PUE参数.json'
DATA = json.loads(PATH.read_text(encoding='utf-8'))
PROFILES = {row['key']: row for row in DATA['profiles']}
assert len(PROFILES) == len(DATA['profiles'])
assert all(Decimal(row['pue']) >= 1 and row['url'].startswith('https://') for row in PROFILES.values())


def conversion(batch, year):
    matches = [r for r in DATA['batches'] if r['batch'] == batch and str(year) in r['gross_mw']]
    if not matches:
        return None
    assert len(matches) == 1
    row = matches[0]
    profile = PROFILES[row['profile']]
    gross, pue = Decimal(row['gross_mw'][str(year)]), Decimal(profile['pue'])
    return {'gross': gross, 'pue': pue, 'it': gross / pue, 'profile': profile}


def budget(batch, year, previous_it):
    item = conversion(batch, year)
    return item['it'] if item else Decimal(str(previous_it))


def source_id(batch, year):
    item = conversion(batch, year)
    return item['profile']['source_id'] if item else None


def rounding_note(total, *parts):
    difference = abs(int(total) - sum(int(part) for part in parts))
    if not difference:
        return ''
    return (f'合计由未取整的分代数量相加后四舍五入，分代整数分别四舍五入，存在{difference}颗尾差。')


def boundary_text(batch, year):
    from stock_report import report_number
    item = conversion(batch, year)
    if not item:
        return ''
    profile = item['profile']
    assumption = '暂按Google自营园区假设，' if profile['key'] == 'google_owned' else ''
    return (f"按园区整站情景采用{report_number(item['gross'])} MW，{assumption}"
            f"除以{profile['name']} PUE {profile['pue']}，得{report_number(item['it'])} IT MW。"
            f"PUE依据为{profile['publisher']}的{profile['basis']}，非本批次园区实测。")


def render_table(table, link, registry_url, index_url):
    rows = [[p['name'], p['pue'], p['period'], p['basis'],
             link(p['publisher'] + '原文', p['url']) + ' · ' + link('归档', index_url + '#' + p['source_id']),
             escape(p['note'])] for p in DATA['profiles']]
    return (f'<p>PUE参数更新于{DATA["updated"]}。2026、2027年功率边界未明确的批次先按园区整站情景计入，再除以本表PUE换算IT功率。'
            '明确IT功率、直接披露颗数及由颗数反算的IT容量不重复扣除。PUE是参数，保留两位小数。</p>'
            + table(['厂商／园区类型', '采用PUE', '统计期／版本', '依据类型', '来源', '适用范围与限制'], rows)
            + '<p>规模显示保留小数点后1位，合计按底稿完整精度计算。分项显示值相加可能与显示合计存在舍入差异。</p>'
            + '<p>' + link('下载PUE参数登记表（JSON）', registry_url)
            + ' · ' + link('下载PUE参数表（CSV）', registry_url.rsplit("/", 1)[0] + "/" + quote("PUE参数.csv"))
            + ' · ' + link('2026—2027年整站转IT及芯片重算明细（CSV）', registry_url.rsplit("/", 1)[0] + "/" + quote("PUE重算明细_2026-2027.csv"))
            + '。新增厂商时增加参数记录及批次映射，网页参数表自动读取。2028—2030年沿用原研究口径，待另行复核。</p>')


def power_analysis(row, parameters, t2_share=Decimal('0.5')):
    if row['指标'] != '芯片':
        return None
    batch, year = row['批次'], row['年末']
    item = conversion(batch, year)
    if not item:
        return None
    from cluster_parameters import it_kw, chip_count, trainium_mix
    from stock_report import report_number as fmt, stock_number
    count = int(row['采用值'])
    mw = item['it']
    wan = stock_number('芯片', count)
    prefix = f"{year}年按项目情景采用园区整站功率{fmt(item['gross'])} MW，PUE {item['pue']}，折为{fmt(mw)} IT MW，"
    formula = boundary_text(batch, year)
    if batch == '新增 Trainium 混合批次':
        a, b = mw * t2_share, mw * (1 - t2_share)
        ka, kb = it_kw(parameters, 'T2'), it_kw(parameters, 'T3')
        na, nb = chip_count(a, ka), chip_count(b, kb)
        assert trainium_mix(parameters, mw, t2_share=t2_share)[0] == count
        summary = prefix + f"按Trainium2/Trainium3各{fmt(t2_share * 100, 0)}%功率分配，折算Trainium2约{stock_number('芯片', na)}万颗、Trainium3约{stock_number('芯片', nb)}万颗，合计{wan}万颗。"
        formula += (f"Trainium2按 {fmt(a)} IT MW ÷ {fmt(ka, 3)} kW/颗，约 {na:,} 颗。"
                    f"Trainium3按 {fmt(b)} IT MW ÷ {fmt(kb, 3)} kW/颗，约 {nb:,} 颗。与基础百万颗的重叠及实际交付待核。")
        formula += rounding_note(count, na, nb)
    else:
        model, label, places = {
            '2026 TPU 扩容批次': ('I7', 'TPU7x（Ironwood）', 3),
            '新一代 TPU 框架': ('8I', 'TPU 8i', 4),
            'Azure GPU 批次': ('GB300', 'GB300 NVL72', 3),
            'Helios MI455X 首批': ('MI', 'Helios MI455X', 4),
        }[batch]
        kw = it_kw(parameters, model)
        if model == 'MI':
            racks = int(mw * 1000 // (kw * 72))
            assert racks * 72 == count
            formula += f"每架72颗MI455X，每架分摊集群IT功耗{fmt(kw * 72)} kW，{fmt(mw)} IT MW ÷ {fmt(kw * 72)} kW/架，向下取整为{racks:,}架，合计 {count:,} 颗，即{wan}万颗。"
        else:
            assert chip_count(mw, kw) == count
            formula += f"{label}按 {fmt(mw)} IT MW ÷ {fmt(kw, places)} kW/颗，约 {count:,} 颗，即{wan}万颗。"
        summary = prefix + f"按{label}集群技术参数，折算芯片约{wan}万颗。"
        if batch == '2026 TPU 扩容批次' and year == '2027':
            summary += '沿用2026年批次，假设2027年末继续留用。'
            formula += '假设该批芯片留用至2027年末。'
    return {'summary': summary, 'formula': formula}


def export_tables(stock_rows):
    """导出可下载参数表与全精度复算明细，重复构建保留首次复算前数量。"""
    folder = PATH.parent
    detail_path = folder / 'PUE重算明细_2026-2027.csv'
    previous = {}
    if detail_path.exists():
        with detail_path.open(encoding='utf-8-sig') as stream:
            previous = {(r['年末'], r['批次']): r['重算前芯片颗数'] for r in csv.DictReader(stream)}
    with (folder / 'PUE参数.csv').open('w', encoding='utf-8-sig', newline='') as stream:
        writer = csv.writer(stream, lineterminator='\n')
        writer.writerow(['参数键','厂商或园区类型','PUE','统计期或版本','依据','发布方','原始网址','适用限制'])
        for p in DATA['profiles']:
            writer.writerow([p[k] for k in ['key','name','pue','period','basis','publisher','url','note']])
    with detail_path.open('w', encoding='utf-8-sig', newline='') as stream:
        writer = csv.writer(stream, lineterminator='\n')
        writer.writerow(['年末','批次','PUE类型','园区整站MW','PUE','折算IT MW（完整精度）','重算前芯片颗数','重算后芯片颗数','信源ID'])
        for r in stock_rows:
            c = conversion(r['批次'], r['年末'])
            if r['指标'] != '芯片' or not c:
                continue
            key = (str(r['年末']), r['批次'])
            writer.writerow([*key, c['profile']['name'], c['gross'], c['pue'], c['it'],
                             previous.get(key, r['采用值']), r['采用值'], r['信源ID']])
