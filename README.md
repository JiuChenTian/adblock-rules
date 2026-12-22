# adblock-rules

个人整理的广告拦截规则，供 AdGuard / AdGuard Home 订阅使用。

## 文件说明

| 文件 | 说明 |
| --- | --- |
| `black-up.txt` | 拦截规则。依次为：自定义规则（按软件/来源注释分割）、anti-AD 主体全部拦截规则、AdBlock DNS 合并规则（已除重） |
| `white-up.txt` | 放行规则（防误杀）。仅保留自定义规则（按软件/来源注释分割），**不含** anti-AD 自带白名单，也**不含** AdBlock DNS 的白名单 |

## 来源声明

- **主体规则**来自开源项目 [anti-AD](https://github.com/privacy-protection-tools/anti-AD)
  （本仓库收录版本：20261217132742）。本项目仅对其做拆分与整理，功劳归属原项目及其维护者，
  使用请遵守原项目的许可条款。
- **自定义规则部分**来自仓库主人自用的补充规则，经按实际使用场景整理、按软件/来源注释并逐条核查。
- **第三部分（AdBlock DNS 合并规则）**来自开源项目
  [217heidai/adblockfilters](https://github.com/217heidai/adblockfilters)
  （收录版本：20261029045317，已与前两部分除重），功劳归属原项目及上游各规则源。

## 订阅方法（AdGuard / AdGuard Home）

在「过滤器 → 添加过滤列表（订阅）」中分别添加。每条提供官方链接与加速镜像，
**优先使用加速镜像**；若镜像更新不及时（jsdelivr 缓存约 12 小时），可换回官方链接：

**黑名单（black-up.txt）**

- 官方：`https://raw.githubusercontent.com/JiuChenTian/adblock-rules/main/black-up.txt`
- 加速（jsDelivr，推荐）：`https://cdn.jsdelivr.net/gh/JiuChenTian/adblock-rules@main/black-up.txt`
- 加速（Fastly 节点）：`https://fastly.jsdelivr.net/gh/JiuChenTian/adblock-rules@main/black-up.txt`
- 加速（Cloudflare 节点）：`https://testingcf.jsdelivr.net/gh/JiuChenTian/adblock-rules@main/black-up.txt`
- 加速（ghproxy）：`https://ghproxy.net/https://raw.githubusercontent.com/JiuChenTian/adblock-rules/main/black-up.txt`

**白名单（white-up.txt）**

- 官方：`https://raw.githubusercontent.com/JiuChenTian/adblock-rules/main/white-up.txt`
- 加速（jsDelivr，推荐）：`https://cdn.jsdelivr.net/gh/JiuChenTian/adblock-rules@main/white-up.txt`
- 加速（Fastly 节点）：`https://fastly.jsdelivr.net/gh/JiuChenTian/adblock-rules@main/white-up.txt`
- 加速（Cloudflare 节点）：`https://testingcf.jsdelivr.net/gh/JiuChenTian/adblock-rules@main/white-up.txt`
- 加速（ghproxy）：`https://ghproxy.net/https://raw.githubusercontent.com/JiuChenTian/adblock-rules/main/white-up.txt`

以上链接均已实测可用（HTTP 200，内容与官方一致）。

## 说明

1. 白名单规则（`@@` + `$important`）优先于任何拦截规则，两个列表的订阅顺序不影响结果。
2. `white-up.txt` 仅含自定义白名单，不含 anti-AD 自带白名单（109 条），也不含 AdBlock DNS 的白名单（197 条）：
   若同时订阅 anti-AD 主列表或 AdBlock DNS 源列表则无影响；
   若仅订阅本仓库两个文件，原被上述来源放行的域名可能被黑名单拦截，
   出现误杀时可按白名单中的分组格式自行补充放行规则。
3. 黑名单中 8 个追踪/遥测域名（tracking.miui.com 等）经实测拦截会导致相关应用无法打开，
   已在白名单中放行，黑名单中不再拦截（详见黑名单顶部注释）。
