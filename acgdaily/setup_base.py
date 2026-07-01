"""一键创建飞书多维表格并配置字段，回填 config.json。

用法: python -m acgdaily setup-base [--name 动漫游戏资讯库]
"""
from . import feishu
from .config import load_config, save_config


def run(name="动漫游戏资讯库"):
    cfg = load_config()
    fn = cfg["field_names"]

    print(f"检查 lark-cli 授权 ...")
    feishu.check_auth()

    print(f"创建多维表格「{name}」 ...")
    base_token, url = feishu.create_base(name)
    table_id = feishu.first_table_id(base_token)
    print(f"  base_token = {base_token}")
    print(f"  table_id   = {table_id}")
    print(f"  url        = {url}")

    # 默认表结构: 附件/文本/单选/日期。改造成我们需要的字段。
    fields = feishu.list_fields(base_token, table_id)
    by_type = {}
    for f in fields:
        by_type.setdefault(f["type"], []).append(f)

    print("配置字段 ...")
    # 主字段(文本) -> 标题
    text_field = by_type.get("text", [None])[0]
    if text_field:
        feishu.update_field(base_token, table_id, text_field["id"],
                            {"name": fn["title"], "type": "text"})
    # 单选 -> 是否过线
    sel_field = by_type.get("select", [None])[0]
    if sel_field:
        feishu.update_field(base_token, table_id, sel_field["id"],
                            {"name": fn["passed"], "type": "select", "multiple": False,
                             "options": [{"name": "是"}, {"name": "否"}]})

    # 补建其余字段
    to_create = [
        {"name": fn["domain"], "type": "select", "multiple": False,
         "options": [{"name": "游戏"}, {"name": "动画"}]},
        {"name": fn["region"], "type": "select", "multiple": False,
         "options": [{"name": "国内"}, {"name": "海外"}]},
        {"name": fn["source"], "type": "text"},
        {"name": fn["score"], "type": "number"},
        {"name": fn["why"], "type": "text"},
        {"name": fn["angles"], "type": "text"},
    ]
    existing_names = {f["name"] for f in feishu.list_fields(base_token, table_id)}
    for spec in to_create:
        if spec["name"] in existing_names:
            continue
        feishu.create_field(base_token, table_id, spec)
        print(f"  + {spec['name']}")

    # 回填 config
    cfg["feishu"]["base_token"] = base_token
    cfg["feishu"]["table_id"] = table_id
    cfg["feishu"]["table_url"] = url
    save_config(cfg)
    print(f"\n完成！已回填 config.json。表格链接：{url}")
    return base_token, table_id, url
