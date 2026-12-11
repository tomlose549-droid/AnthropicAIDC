"""校验用户已确认的浮框内容；更新快照须先取得用户明确同意。"""
import json


def locked_popup_state(payload, key):
    rows = payload["groups"][key]
    refs = sorted({source for row in rows for source in row["sources"]})
    return {"rows": rows,
            "sources": {key: payload["sources"][key] for key in refs},
            "popupSources": {key: payload["popupSources"][key] for key in refs if key in payload["popupSources"]}}


def assert_locked_popup(path, payload):
    locked = json.loads(path.read_text(encoding="utf-8"))
    key = locked["group"] if locked["group"] in payload["groups"] else locked.get("display_group", locked["group"])
    if locked_popup_state(payload, key) != locked["snapshot"]:
        label = locked.get("label", "2026年紫色柱状图浮框")
        raise ValueError(label + "包含用户已确认内容。任何数字或文字变更均须先获得用户明确同意；未经同意不得更新锁定快照。")
