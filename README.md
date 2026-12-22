# adblock-rules

个人整理的广告拦截规则，供 **AdGuard / AdGuard Home** 订阅使用。

## 文件说明

| 文件 | 说明 |
| --- | --- |
| `black-up.txt` | 拦截规则（黑名单）。依次为：① 自定义规则（按软件/来源注释分割）→ ② anti-AD 主体拦截规则 → ③ 上游合并规则（AdBlock DNS 的 16 个上游源，已除重）。由 GitHub Actions **每 24 小时自动同步**第③部分 |
| `white-up.txt` | 放行规则（白名单，防误杀）。仅含自定义规则，**不包含** anti-AD 自带白名单，也**不包含**任何上游源（AdBlock DNS 等）的白名单。**不会被自动任务修改** |

## 自动同步机制

仓库内置 GitHub Actions 工作流 [`.github/workflows/sync-upstream.yml`](.github/workflows/sync-upstream.yml)：

- **频率**：每 24 小时自动运行一次（也可在 Actions 页面手动触发）；
- **做什么**：拉取下方 16 个上游源的黑名单 → **按 anti-AD 订阅格式标准过滤**（见下）→ 与现有规则除重 → 控制总规则数上限 → 仅重写 `black-up.txt` 的第③部分；
- **不做什么**：**绝不修改** `white-up.txt`、第①部分自定义规则、第②部分 anti-AD 主体规则；不同步任何白名单（`@@` 规则）。

### 规则格式标准（以 anti-AD 订阅为准）

[anti-AD](https://anti-ad.net/adguard.txt) 订阅中全部规则均为纯 `||domain^` 形式。本仓库上游同步以此为标准排除不适配规则：

- ✅ 保留：`||domain^`（域名仅含 `A-Za-z0-9.*-`，与 anti-AD 一致，含少量 `*` 通配）；
- ❌ 排除：白名单（`@@`）、正则规则（`/.../`）、带选项规则（`$xxx`，统一剥离选项转为纯域名形式）、**IP 地址域名**、**下划线域名**及其他非法字符域名。

### 规则数上限（272,510 条）

经实测，AdGuard 只能完整加载 **272,510 条**规则。同步脚本会控制总规则数（域名 + 正则）不超过该上限；超限时按源优先级从尾部截断——**DNS-Blocklists PRO mini 与 StevenBlack hosts 体量最大且重复度高，固定为最低优先级，超限时最先被截掉**，其余源完整保留。

### 上游源列表（第③部分数据来源）

以下 16 个源即 [AdBlock DNS](https://github.com/217heidai/adblockfilters) 的上游，本仓库直接对接源头、不再经由 AdBlock DNS 中转：

| # | 规则源 | 类型 | 原始链接 |
| --- | --- | --- | --- |
| 1 | AdGuard Base filter | filter | [link](https://raw.githubusercontent.com/AdguardTeam/FiltersRegistry/master/filters/filter_2_Base/filter.txt) |
| 2 | AdGuard Chinese filter | filter | [link](https://raw.githubusercontent.com/AdguardTeam/FiltersRegistry/master/filters/filter_224_Chinese/filter.txt) |
| 3 | AdGuard Mobile Ads filter | filter | [link](https://raw.githubusercontent.com/AdguardTeam/AdguardFilters/master/MobileFilter/sections/adservers.txt) |
| 4 | AdGuard DNS filter | filter | [link](https://adguardteam.github.io/AdGuardSDNSFilter/Filters/filter.txt) |
| 5 | AdRules DNS List | filter | [link](https://raw.githubusercontent.com/Cats-Team/AdRules/main/dns.txt) |
| 6 | CJX's Annoyance List | filter | [link](https://raw.githubusercontent.com/cjx82630/cjxlist/master/cjx-annoyance.txt) |
| 7 | EasyList | filter | [link](https://easylist-downloads.adblockplus.org/easylist.txt) |
| 8 | EasyList China | filter | [link](https://easylist-downloads.adblockplus.org/easylistchina.txt) |
| 9 | EasyPrivacy | filter | [link](https://easylist-downloads.adblockplus.org/easyprivacy.txt) |
| 10 | xinggsf mv | filter | [link](https://raw.githubusercontent.com/xinggsf/Adblock-Plus-Rule/master/mv.txt) |
| 11 | jiekouAD | filter | [link](https://raw.githubusercontent.com/damengzhu/banad/main/jiekouAD.txt) |
| 12 | AWAvenue Ads Rule | dns | [link](https://raw.githubusercontent.com/TG-Twilight/AWAvenue-Ads-Rule/main/AWAvenue-Ads-Rule.txt) |
| 13 | DNS-Blocklists PRO mini ⚠️低优先级 | dns | [link](https://raw.githubusercontent.com/hagezi/dns-blocklists/main/adblock/pro.mini.txt) |
| 14 | OISD Basic | dns | [link](https://abp.oisd.nl/basic/) |
| 15 | StevenBlack hosts ⚠️低优先级 | host | [link](https://raw.githubusercontent.com/StevenBlack/hosts/master/hosts) |
| 16 | Pollock hosts | host | [link](https://someonewhocares.org/hosts/hosts) |

> 注：第 15、16 项为 hosts 格式，同步时自动转换为 `\|\|domain^` 域名规则；所有源的白名单（`@@`）、正则规则（`/.../`）、带选项规则均按 anti-AD 格式标准被过滤或转换。标 ⚠️ 的两源因超出规则数上限，当前版本中已被截断（见上节）。

## 来源声明

- **第①部分（自定义规则）**：仓库主人自用补充规则，按实际使用场景整理、逐条核查。
- **第②部分（anti-AD 主体）**：来自开源项目 [anti-AD](https://github.com/privacy-protection-tools/anti-AD)（收录版本：20261217132742）。本项目仅做拆分整理，功劳归属原项目及维护者，使用请遵守其许可条款。
- **第③部分（上游合并规则）**：直接对接上表 16 个上游源（即 AdBlock DNS 的上游），不再经由 [217heidai/adblockfilters](https://github.com/217heidai/adblockfilters) 中转。功劳归属各原项目及维护者。

## 订阅方法（AdGuard / AdGuard Home）

在「过滤器 → 添加过滤列表（订阅）」中分别添加。**优先使用加速镜像**；若镜像缓存未及时更新（jsDelivr 约 12 小时），可换回官方链接或 ghproxy（直接回源、无缓存）。

**黑名单（black-up.txt）**

- 官方：`https://raw.githubusercontent.com/JiuChenTian/adblock-rules/main/black-up.txt`
- 加速（jsDelivr，推荐）：`https://cdn.jsdelivr.net/gh/JiuChenTian/adblock-rules@main/black-up.txt`
- 加速（Fastly 节点）：`https://fastly.jsdelivr.net/gh/JiuChenTian/adblock-rules@main/black-up.txt`
- 加速（Cloudflare 节点）：`https://testingcf.jsdelivr.net/gh/JiuChenTian/adblock-rules@main/black-up.txt`
- 加速（ghproxy，无缓存）：`https://ghproxy.net/https://raw.githubusercontent.com/JiuChenTian/adblock-rules/main/black-up.txt`

**白名单（white-up.txt）**

- 官方：`https://raw.githubusercontent.com/JiuChenTian/adblock-rules/main/white-up.txt`
- 加速（jsDelivr，推荐）：`https://cdn.jsdelivr.net/gh/JiuChenTian/adblock-rules@main/white-up.txt`
- 加速（Fastly 节点）：`https://fastly.jsdelivr.net/gh/JiuChenTian/adblock-rules@main/white-up.txt`
- 加速（Cloudflare 节点）：`https://testingcf.jsdelivr.net/gh/JiuChenTian/adblock-rules@main/white-up.txt`
- 加速（ghproxy，无缓存）：`https://ghproxy.net/https://raw.githubusercontent.com/JiuChenTian/adblock-rules/main/white-up.txt`

以上链接均已实测可用（HTTP 200，内容与官方一致）。

## 说明

1. 白名单规则（`@@` + `$important`）优先于任何拦截规则，两个列表的订阅顺序不影响结果。
2. `white-up.txt` 仅含自定义白名单，不含 anti-AD 自带白名单（109 条），也不含上游源的白名单：若同时订阅 anti-AD 主列表或各上游源列表则无影响；若仅订阅本仓库两个文件，原被上述来源放行的域名可能被黑名单拦截，出现误杀时可按白名单中的分组格式自行补充放行规则。
3. 黑名单中 8 个追踪/遥测域名（tracking.miui.com 等）经实测拦截会导致相关应用无法打开，已在白名单中放行，黑名单中不再拦截（详见黑名单顶部注释）。
4. 自动同步仅更新第③部分上游规则；如需调整自定义规则或 anti-AD 主体，请直接编辑对应部分并推送，自动任务不会覆盖这些修改。