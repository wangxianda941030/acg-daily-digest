"""飞书多维表格封装（基于 lark-cli 命令行）。

依赖：已安装并授权 lark-cli（见 docs/feishu-setup.md）。
本模块只用 subprocess 调 lark-cli，不直接碰 HTTP，鉴权完全交给 lark-cli。
"""
import json
import subprocess


def _run(args):
    """执行 lark-cli 命令，返回解析后的 JSON（失败抛异常）。"""
    cmd = ["lark-cli"] + args + ["--as", "user", "--format", "json"]
    p = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8")
    out = (p.stdout or "").strip()
    try:
        data = json.loads(out)
    except Exception:
        raise RuntimeError(f"lark-cli 输出无法解析: {out[:300]} | stderr: {p.stderr[:200]}")
    if not data.get("ok", False):
        err = data.get("error", {})
        raise RuntimeError(f"lark-cli 报错: {err.get('type')}/{err.get('subtype')} "
                           f"- {err.get('message')}")
    return data


def check_auth():
    """检查 lark-cli 是否已授权，返回 True/False。"""
    try:
        p = subprocess.run(["lark-cli", "auth", "status"],
                           capture_output=True, text=True, encoding="utf-8")
        return p.returncode == 0 and ("ou_" in (p.stdout or "") or "user" in (p.stdout or ""))
    except FileNotFoundError:
        raise RuntimeError("未找到 lark-cli，请先安装：npm install -g @larksuite/cli")


def create_base(name, time_zone="Asia/Shanghai"):
    d = _run(["base", "+base-create", "--name", name, "--time-zone", time_zone])
    b = d["data"]["base"]
    return b["base_token"], b["url"]


def first_table_id(base_token):
    d = _run(["base", "+table-list", "--base-token", base_token])
    return d["data"]["tables"][0]["id"]


def list_fields(base_token, table_id):
    d = _run(["base", "+field-list", "--base-token", base_token, "--table-id", table_id])
    return d["data"]["fields"]


def update_field(base_token, table_id, field_id, spec):
    return _run(["base", "+field-update", "--base-token", base_token,
                 "--table-id", table_id, "--field-id", field_id,
                 "--json", json.dumps(spec, ensure_ascii=False), "--yes"])


def create_field(base_token, table_id, spec):
    return _run(["base", "+field-create", "--base-token", base_token,
                 "--table-id", table_id, "--json", json.dumps(spec, ensure_ascii=False)])


def batch_create(base_token, table_id, batch_path):
    """batch_path 用相对路径调用更稳。返回写入条数。"""
    d = _run(["base", "+record-batch-create", "--base-token", base_token,
              "--table-id", table_id, "--json", f"@{batch_path}"])
    return len(d["data"].get("data", []))


def existing_titles(base_token, table_id, limit=200):
    """读取表内已有记录，返回所有较长的文本单元（用于标题去重）。"""
    d = _run(["base", "+record-list", "--base-token", base_token,
              "--table-id", table_id, "--limit", str(limit)])
    rows = d["data"].get("data", [])
    titles = []
    for r in rows:
        cand = [x for x in r if isinstance(x, str) and len(x) > 8]
        if cand:
            titles.append(cand[0])
    return titles
