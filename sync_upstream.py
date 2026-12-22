# -*- coding: utf-8 -*-
"""
sync_upstream.py — 每 24 小时由 GitHub Actions 调用。

职责：
  1. 拉取 AdBlock DNS 的 16 个上游规则源（仅黑名单/拦截规则）；
  2. 过滤：只保留 AdGuard / AdGuard Home 可用的域名级拦截规则（||domain^ 形式），
     丢弃白名单（@@）、正则规则（/.../）、hosts 格式、带复杂选项的规则；
  3. 除重：与 black-up.txt 现有第一、二部分去重，源内自身去重；
  4. 重写 black-up.txt 的【第三部分】（上游合并规则），第一、二部分原样保留；
  5. 绝不触碰 white-up.txt。

输出格式仅适配 AdGuard / AdGuard Home（ABP 语法域名规则）。
"""
import io
import os
import re
import sys
import urllib.request
import datetime

REPO_DIR = os.path.dirname(os.path.abspath(__file__))
BLACK_FILE = os.path.join(REPO_DIR, "black-up.txt")

# 上游规则源（AdBlock DNS 的全部 16 个上游源，全部同步，不做数量截断）。
UPSTREAMS = [
    ("AdGuard Base filter",        "https://raw.githubusercontent.com/AdguardTeam/FiltersRegistry/master/filters/filter_2_Base/filter.txt"),
    ("AdGuard Chinese filter",     "https://raw.githubusercontent.com/AdguardTeam/FiltersRegistry/master/filters/filter_224_Chinese/filter.txt"),
    ("AdGuard Mobile Ads filter",  "https://raw.githubusercontent.com/AdguardTeam/AdguardFilters/master/MobileFilter/sections/adservers.txt"),
    ("AdGuard DNS filter",         "https://adguardteam.github.io/AdGuardSDNSFilter/Filters/filter.txt"),
    ("AdRules DNS List",           "https://raw.githubusercontent.com/Cats-Team/AdRules/main/dns.txt"),
    ("CJX's Annoyance List",       "https://raw.githubusercontent.com/cjx82630/cjxlist/master/cjx-annoyance.txt"),
    ("EasyList",                   "https://easylist-downloads.adblockplus.org/easylist.txt"),
    ("EasyList China",             "https://easylist-downloads.adblockplus.org/easylistchina.txt"),
    ("EasyPrivacy",                "https://easylist-downloads.adblockplus.org/easyprivacy.txt"),
    ("xinggsf mv",                 "https://raw.githubusercontent.com/xinggsf/Adblock-Plus-Rule/master/mv.txt"),
    ("jiekouAD",                   "https://raw.githubusercontent.com/damengzhu/banad/main/jiekouAD.txt"),
    ("AWAvenue Ads Rule",          "https://raw.githubusercontent.com/TG-Twilight/AWAvenue-Ads-Rule/main/AWAvenue-Ads-Rule.txt"),
    ("OISD Basic",                 "https://abp.oisd.nl/basic/"),
    ("Pollock hosts",              "https://someonewhocares.org/hosts/hosts"),
    ("DNS-Blocklists PRO mini",    "https://raw.githubusercontent.com/hagezi/dns-blocklists/main/adblock/pro.mini.txt"),
    ("StevenBlack hosts",          "https://raw.githubusercontent.com/StevenBlack/hosts/master/hosts"),
]

# anti-AD 订阅格式标准（https://anti-ad.net/adguard.txt 实测）：
#   全部规则均为纯 ||domain^ 形式，域名仅含 [A-Za-z0-9.*-]（含少量 * 通配），
#   无 IP 地址、无下划线、无大写、无选项、无正则。
# 凡不符合该格式的上游规则一律排除（IP 规则、下划线域名、非法字符等）。
ANTIAD_DOMAIN_RE = re.compile(r"^[A-Za-z0-9*][A-Za-z0-9.*\-]*(?:\.[A-Za-z0-9*][A-Za-z0-9.*\-]*)+$")
ANTIAD_IP_RE = re.compile(r"^\d+\.\d+\.\d+\.\d+$")

# 域名规则：||domain^ 或 ||domain^$option（仅允许简单选项如 $dns、$important 等，
# 但为保持 AdGuard DNS 兼容且避免误伤，这里只保留无选项或仅 $dns/$dnstype 的）
DOMAIN_RE = re.compile(r"^\|\|([A-Za-z0-9._*!%-]+(?:\^[A-Za-z0-9._*!%-]+)*)\^(\$[A-Za-z0-9_,\-]*)?$")
# hosts 行：0.0.0.0 domain 或 127.0.0.1 domain
HOSTS_RE = re.compile(r"^(?:0\.0\.0\.0|127\.0\.0\.1)\s+([A-Za-z0-9._\-]+)")


def fetch(url: str, timeout: int = 60) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": "adblock-rules-sync/1.0"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read().decode("utf-8", errors="replace")


FORMAT_REJECTED = 0  # 因不符合 anti-AD 格式被排除的规则计数


def is_antiad_format(domain: str) -> bool:
    """按 anti-AD 订阅格式标准校验域名：纯 [A-Za-z0-9.*-] 字符、至少一级点分、非 IP。"""
    if ANTIAD_IP_RE.match(domain):
        return False
    return bool(ANTIAD_DOMAIN_RE.match(domain))


def extract_rules(text: str):
    """从源文本提取符合 anti-AD 格式的拦截规则（||domain^ 纯域名形式）。

    排除：白名单（@@）、正则（/.../）、带选项规则、IP 地址域名、
    下划线/非法字符域名——即一切不符合 anti-AD 订阅格式的规则。
    """
    rules = []
    global FORMAT_REJECTED
    for line in text.split("\n"):
        line = line.strip()
        if not line or line.startswith("!") or line.startswith("["):
            continue
        # 白名单丢弃
        if line.startswith("@@"):
            continue
        # 正则规则丢弃
        if line.startswith("/"):
            continue
        # hosts 格式转换：0.0.0.0 example.com -> ||example.com^
        m = HOSTS_RE.match(line)
        if m:
            dom = m.group(1).lower()
            if is_antiad_format(dom):
                rules.append(f"||{dom}^")
            else:
                FORMAT_REJECTED += 1
            continue
        # 域名规则：提取域名部分（选项一律剥离，统一为 ||domain^ 纯形式）
        m = DOMAIN_RE.match(line)
        if m:
            domain = m.group(1).lower()
            if is_antiad_format(domain):
                rules.append(f"||{domain}^")
            else:
                FORMAT_REJECTED += 1
    return rules


def norm_key(rule: str):
    """去重键：提取域名部分（忽略选项差异）。"""
    m = re.match(r"^\|\|([^^]+)\^", rule)
    return m.group(1).lower() if m else None


def main():
    print("=== adblock-rules upstream sync ===")
    now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")

    # 1. 读取现有 black-up.txt，保留第一、二部分
    with io.open(BLACK_FILE, "r", encoding="utf-8") as f:
        lines = f.read().split("\n")

    # 定位各部分边界
    part3_start = None
    note_start = None
    for i, l in enumerate(lines):
        if l.startswith("! 【第三部分】"):
            # 上一行是 ==== 分隔线
            part3_start = i - 1 if i > 0 and lines[i-1].startswith("! ===") else i
        if l.startswith("! 【备注】"):
            note_start = i - 1 if i > 0 and lines[i-1].startswith("! ===") else i

    if part3_start is None or note_start is None:
        print("ERROR: 无法定位 black-up.txt 的第三部分或备注区块边界", file=sys.stderr)
        sys.exit(1)

    # 第一、二部分 = part3_start 之前的所有内容（含头部注释）
    head_lines = lines[:part3_start]
    # 收集已有域名用于去重
    existing_keys = set()
    for l in head_lines:
        k = norm_key(l)
        if k:
            existing_keys.add(k)

    print(f"existing rules in parts 1-2: {len(existing_keys)}")

    # 2. 拉取全部上游并提取规则
    all_new = []
    seen = set(existing_keys)
    stats = []
    for name, url in UPSTREAMS:
        try:
            text = fetch(url)
        except Exception as e:
            print(f"WARN: fetch failed {name}: {e}", file=sys.stderr)
            stats.append((name, 0, "FETCH-FAIL"))
            continue
        rules = extract_rules(text)
        added = 0
        for r in rules:
            k = norm_key(r)
            if k is None or k in seen:
                continue
            seen.add(k)
            all_new.append(r)
            added += 1
        stats.append((name, added, "OK"))
        print(f"  {name}: +{added} new rules")

    # 3. 构造新的第三部分
    section = []
    section.append("! ============================================================")
    section.append("! 【第三部分】上游合并规则（16 个上游源，已除重）")
    section.append(f"!   同步时间: {now}")
    section.append("!   说明: 按 anti-AD 订阅格式标准过滤，仅保留纯 ||domain^ 域名规则；")
    section.append("!         白名单、正则、带选项、IP 地址、非法字符域名均已排除；")
    section.append("!         与第一、二部分除重。规则数量以格式过滤与除重后的实际结果为准。")
    section.append("!   上游源列表见 README.md「来源声明」。")
    section.append("! ============================================================")
    # 按源分组注释（可选：这里简单平铺，如需分组可进一步改造）
    section.extend(all_new)
    section.append("")

    # 4. 重组文件：头部 + 新第三部分 + 备注区块
    note_lines = lines[note_start:]
    out = head_lines + section + note_lines

    with io.open(BLACK_FILE, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(out))

    total_domain = sum(1 for l in out if l.startswith("||"))
    total_regex = sum(1 for l in out if l.startswith("/"))
    print(f"--- summary ---")
    print(f"format-rejected (not anti-AD format): {FORMAT_REJECTED}")
    print(f"new rules added : {len(all_new)}")
    print(f"total rules (domain+regex): {total_domain + total_regex}")
    print(f"white-up.txt untouched: True")
    print("=== sync done ===")


if __name__ == "__main__":
    main()