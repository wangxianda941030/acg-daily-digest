"""配置与路径工具。"""
import json
import os

# 项目根目录 = 本文件上两级
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONFIG_DIR = os.path.join(ROOT, "config")
CONFIG_PATH = os.path.join(CONFIG_DIR, "config.json")
CONFIG_EXAMPLE = os.path.join(CONFIG_DIR, "config.example.json")
SOURCES_PATH = os.path.join(CONFIG_DIR, "sources.json")
DEFAULT_OUTDIR = os.path.join(ROOT, "out")


def _strip_comments(obj):
    """递归去掉以 _comment 开头的键，便于配置文件里写注释。"""
    if isinstance(obj, dict):
        return {k: _strip_comments(v) for k, v in obj.items() if not k.startswith("_")}
    if isinstance(obj, list):
        return [_strip_comments(x) for x in obj]
    return obj


def load_config():
    """加载 config.json；不存在时回退到 config.example.json 并提示。"""
    path = CONFIG_PATH if os.path.exists(CONFIG_PATH) else CONFIG_EXAMPLE
    with open(path, "r", encoding="utf-8") as f:
        cfg = _strip_comments(json.load(f))
    cfg["_config_path"] = path
    cfg["_using_example"] = (path == CONFIG_EXAMPLE)
    return cfg


def save_config(cfg):
    """写回 config.json（去掉内部下划线键）。"""
    clean = {k: v for k, v in cfg.items() if not k.startswith("_")}
    os.makedirs(CONFIG_DIR, exist_ok=True)
    with open(CONFIG_PATH, "w", encoding="utf-8", newline="\n") as f:
        json.dump(clean, f, ensure_ascii=False, indent=2)


def load_sources():
    with open(SOURCES_PATH, "r", encoding="utf-8") as f:
        data = _strip_comments(json.load(f))
    return data.get("sources", [])
