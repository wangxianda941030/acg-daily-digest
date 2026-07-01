"""acgdaily 命令行入口。

子命令:
  setup-base   一键创建飞书表并配置字段（首次用）
  fetch        抓取 RSS，产出原料清单（news md/json）
  build        从打分结果 scored.json 生成选题卡与 batch.json
  push         把 batch.json 写入飞书表（自动去重）
  run          一站式: fetch -> 提示打分 -> (打分后) build+push

打分说明: 打分需要"读懂内容做判断"，本工具默认交给你/AI 完成——
fetch 后会生成 out/acg_*.md，把它交给 AI（或人工）按 5 维打分，
产出 out/scored.json，再执行 build+push。详见 README。
"""
import argparse
import datetime as dt
import json
import os
import sys

from . import fetch as fetchmod
from . import cards as cardsmod
from . import feishu
from .config import load_config, load_sources, DEFAULT_OUTDIR


def _today():
    return dt.datetime.now(dt.timezone(dt.timedelta(hours=8))).strftime("%Y-%m-%d")


def cmd_setup_base(args):
    from . import setup_base
    setup_base.run(name=args.name)


def cmd_fetch(args):
    cfg = load_config()
    d = cfg["digest"]
    sources = load_sources()
    outdir = args.outdir or DEFAULT_OUTDIR
    os.makedirs(outdir, exist_ok=True)

    items, _ = fetchmod.collect(
        sources, days=args.days or d["days"], max_items=d["max_items"],
        anime_min=d["anime_min"], domain=args.domain, region=args.region)

    date = _today()
    md = fetchmod.to_markdown(items, date)
    md_path = os.path.join(outdir, f"acg_{date}.md")
    json_path = os.path.join(outdir, f"acg_{date}.json")
    with open(md_path, "w", encoding="utf-8", newline="\n") as f:
        f.write(md)
    with open(json_path, "w", encoding="utf-8", newline="\n") as f:
        json.dump({"date": date, "count": len(items), "items": items},
                  f, ensure_ascii=False, indent=2)
    print(f"\n原料清单 -> {md_path}")
    print(f"原始数据 -> {json_path}")
    if d.get("enable_cn_anime_search"):
        print("\n[提示] 国产动画无 RSS，请另用联网搜索补充国漫热点后并入打分（见 README）。")
    print("[下一步] 把 acg_*.md 交给 AI 按 5 维打分，产出 out/scored.json，再运行 `build` 和 `push`。")


def cmd_build(args):
    cfg = load_config()
    outdir = args.outdir or DEFAULT_OUTDIR
    scored_path = args.input or os.path.join(outdir, "scored.json")
    with open(scored_path, "r", encoding="utf-8") as f:
        scored = json.load(f)
    passed, paths = cardsmod.build(scored, outdir, cfg["field_names"],
                                   min_score=cfg["digest"]["min_score"])
    print(f"过线 {len(passed)} 条")
    for k, v in paths.items():
        print(f"  {k} -> {v}")


def cmd_push(args):
    cfg = load_config()
    fs = cfg["feishu"]
    if not fs.get("base_token"):
        sys.exit("config.json 里没有 base_token，请先运行 `setup-base`。")
    outdir = args.outdir or DEFAULT_OUTDIR
    batch_path = args.input or os.path.join(outdir, "batch.json")

    with open(batch_path, "r", encoding="utf-8") as f:
        batch = json.load(f)
    fields, rows = batch["fields"], batch["rows"]
    ti = fields.index(cfg["field_names"]["title"])

    # 去重: 读表内已有标题
    if not args.no_dedup:
        existing = feishu.existing_titles(fs["base_token"], fs["table_id"])
        def dup(r):
            t = r[ti]
            return any(t[:12] in e or e[:12] in t for e in existing)
        new_rows = [r for r in rows if not dup(r)]
        skipped = len(rows) - len(new_rows)
    else:
        new_rows, skipped = rows, 0

    if not new_rows:
        print(f"没有新选题可写（去重跳过 {skipped} 条）。")
        return

    # 写去重后的临时 batch
    new_batch = os.path.join(outdir, "batch_new.json")
    with open(new_batch, "w", encoding="utf-8", newline="\n") as f:
        json.dump({"fields": fields, "rows": new_rows}, f, ensure_ascii=False, indent=2)
    rel = os.path.relpath(new_batch)
    n = feishu.batch_create(fs["base_token"], fs["table_id"], rel)
    print(f"写入 {n} 条（去重跳过 {skipped} 条）。表格: {fs.get('table_url')}")


def cmd_run(args):
    """一站式：抓取；若已有 scored.json 则继续 build+push。"""
    cmd_fetch(args)
    outdir = args.outdir or DEFAULT_OUTDIR
    scored_path = os.path.join(outdir, "scored.json")
    if os.path.exists(scored_path):
        print("\n检测到 scored.json，继续生成并写入 ...")
        cmd_build(args)
        cmd_push(args)
    else:
        print("\n未发现 scored.json —— 请先完成打分再运行 `build` + `push`。")


def main():
    ap = argparse.ArgumentParser(prog="acgdaily", description="动漫游戏行业资讯日报工具")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("setup-base", help="一键创建飞书表并配置字段")
    p.add_argument("--name", default="动漫游戏资讯库")
    p.set_defaults(func=cmd_setup_base)

    p = sub.add_parser("fetch", help="抓取 RSS 产出原料清单")
    p.add_argument("--outdir")
    p.add_argument("--days", type=int)
    p.add_argument("--domain", choices=["game", "anime", "all"], default="all")
    p.add_argument("--region", choices=["cn", "global", "all"], default="all")
    p.set_defaults(func=cmd_fetch)

    p = sub.add_parser("build", help="从 scored.json 生成选题卡与 batch.json")
    p.add_argument("--input")
    p.add_argument("--outdir")
    p.set_defaults(func=cmd_build)

    p = sub.add_parser("push", help="把 batch.json 写入飞书（自动去重）")
    p.add_argument("--input")
    p.add_argument("--outdir")
    p.add_argument("--no-dedup", action="store_true")
    p.set_defaults(func=cmd_push)

    p = sub.add_parser("run", help="一站式：fetch (+build+push 若已有 scored.json)")
    p.add_argument("--outdir")
    p.add_argument("--days", type=int)
    p.add_argument("--domain", choices=["game", "anime", "all"], default="all")
    p.add_argument("--region", choices=["cn", "global", "all"], default="all")
    p.add_argument("--input")
    p.add_argument("--no-dedup", action="store_true")
    p.set_defaults(func=cmd_run)

    args = ap.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
