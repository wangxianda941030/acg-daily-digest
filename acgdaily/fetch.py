"""RSS 抓取与聚合模块。"""
import datetime as dt
import hashlib
import re
import urllib.request
import xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/120 Safari/537.36 acg-daily-digest/1.0")

DOMAIN_CN = {"game": "游戏", "anime": "动画"}
REGION_CN = {"cn": "国内", "global": "海外"}
ANIME_KEYWORDS = ("anime", "アニメ", "动画", "manga", "动漫")


def fetch(url, timeout=20):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        raw = r.read()
    for enc in ("utf-8", "gb18030", "latin-1"):
        try:
            return raw.decode(enc)
        except Exception:
            continue
    return raw.decode("utf-8", "ignore")


def clean_text(s):
    if not s:
        return ""
    s = re.sub(r"<!\[CDATA\[|\]\]>", "", s)
    s = re.sub(r"<[^>]+>", "", s)
    s = re.sub(r"&[a-zA-Z#0-9]+;", " ", s)
    s = re.sub(r"\s+", " ", s).strip()
    return s


def parse_date(s):
    if not s:
        return None
    try:
        d = parsedate_to_datetime(s)
        if d.tzinfo is None:
            d = d.replace(tzinfo=dt.timezone.utc)
        return d
    except Exception:
        m = re.search(r"(\d{4})-(\d{2})-(\d{2})", s)
        if m:
            return dt.datetime(int(m[1]), int(m[2]), int(m[3]), tzinfo=dt.timezone.utc)
    return None


def _strip_ns(tag):
    return tag.split("}")[-1]


def parse_feed(xml_text, source):
    """解析单个 feed。source 是 sources.json 里的一项 dict。"""
    name = source["name"]
    domain = source.get("domain", "game")
    region = source.get("region", "global")
    anime_only = source.get("anime_only", False)

    out = []
    try:
        root = ET.fromstring(xml_text)
    except ET.ParseError:
        cleaned = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", "", xml_text)
        try:
            root = ET.fromstring(cleaned)
        except Exception:
            return out

    nodes = root.findall(".//item") or root.findall(
        ".//{http://www.w3.org/2005/Atom}entry")
    for n in nodes:
        rec = {"title": "", "link": "", "desc": "", "pubdate": "",
               "source": name, "domain": domain, "region": region}
        cats = []
        for c in n:
            t = _strip_ns(c.tag)
            if t == "title":
                rec["title"] = clean_text(c.text)
            elif t == "link":
                rec["link"] = (c.text or c.get("href") or "").strip()
            elif t in ("description", "summary", "content", "encoded"):
                if not rec["desc"]:
                    rec["desc"] = clean_text(c.text)
            elif t in ("pubDate", "published", "updated"):
                rec["pubdate"] = (c.text or "").strip()
            elif t == "category":
                cats.append(c.text or c.get("term") or "")
        if anime_only:
            blob = (rec["title"] + " " + " ".join(cats) + " " + rec["desc"][:200]).lower()
            if not any(k in blob for k in ANIME_KEYWORDS):
                continue
        if rec["title"]:
            out.append(rec)
    return out


def collect(sources, days=3, max_items=150, anime_min=40,
            domain="all", region="all", verbose=True):
    """抓取全部源，去重、按天过滤、按领域配额截断。返回 (items, log)。"""
    feeds = list(sources)
    if domain != "all":
        feeds = [s for s in feeds if s.get("domain") == domain]
    if region != "all":
        feeds = [s for s in feeds if s.get("region") == region]

    all_items, log = [], []
    for s in feeds:
        try:
            items = parse_feed(fetch(s["url"]), s)
            all_items.extend(items)
            log.append(f"[OK]   {s['name']:20s} {len(items):3d}")
        except Exception as e:
            log.append(f"[SKIP] {s['name']:20s} {type(e).__name__}")

    # 去重
    seen, uniq = set(), []
    for it in all_items:
        key = re.sub(r"[?#].*$", "", (it["link"].strip() or it["title"])).lower()
        h = hashlib.md5(key.encode("utf-8")).hexdigest()
        if h in seen:
            continue
        seen.add(h)
        uniq.append(it)

    # 日期过滤
    now = dt.datetime.now(dt.timezone.utc)
    if days > 0:
        cutoff = now - dt.timedelta(days=days)
        uniq = [it for it in uniq
                if (parse_date(it["pubdate"]) is None or parse_date(it["pubdate"]) >= cutoff)]

    # 按领域配额截断，保证动画有足够候选
    games = [it for it in uniq if it["domain"] == "game"]
    animes = [it for it in uniq if it["domain"] == "anime"]
    if len(games) + len(animes) > max_items:
        aq = min(len(animes), max(anime_min, max_items // 3))
        uniq = games[: max_items - aq] + animes[:aq]
    else:
        uniq = games + animes

    if verbose:
        from collections import Counter
        dist = Counter(f"{DOMAIN_CN[i['domain']]}·{REGION_CN[i['region']]}" for i in uniq)
        print("\n".join(log))
        print("-" * 44)
        print("分布:", dict(dist), "| 合计", len(uniq))
    return uniq, log


def to_markdown(items, date):
    lines = [f"# 动漫游戏资讯原料 {date}（共 {len(items)} 条）\n"]
    for i, it in enumerate(items, 1):
        tag = f"[{DOMAIN_CN.get(it['domain'],'')}·{REGION_CN.get(it['region'],'')}]"
        lines.append(f"## [{i}] {tag} {it['title']}")
        lines.append(f"- 来源: {it['source']}")
        if it["link"]:
            lines.append(f"- 链接: {it['link']}")
        if it["desc"]:
            lines.append(f"- 摘要: {it['desc'][:280]}")
        lines.append("")
    return "\n".join(lines)
