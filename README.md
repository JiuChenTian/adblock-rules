# adblock-rules

个人整理的广告拦截规则，供 AdGuard / AdGuard Home 订阅使用。

## 文件说明

| 文件 | 说明 |
| --- | --- |
| `黑名单.txt` | 拦截规则。最上方为自定义规则（按软件/来源注释分割），其后为 anti-AD 主体全部拦截规则 |
| `白名单.txt` | 放行规则（防误杀）。仅保留自定义规则（按软件/来源注释分割），**不含** anti-AD 自带白名单 |

## 来源声明

- **主体规则**来自开源项目 [anti-AD](https://github.com/privacy-protection-tools/anti-AD)
  （本仓库收录版本：20261217132742）。本项目仅对其做拆分与整理，功劳归属原项目及其维护者，
  使用请遵守原项目的许可条款。
- **自定义规则部分**来自仓库主人自用的补充规则，经按实际使用场景整理、按软件/来源注释并逐条核查。

## 订阅方法（AdGuard / AdGuard Home）

在「过滤器 → 添加过滤列表（订阅）」中分别添加：

- 黑名单：`https://raw.githubusercontent.com/JiuChenTian/adblock-rules/main/%E9%BB%91%E5%90%8D%E5%8D%95.txt`
- 白名单：`https://raw.githubusercontent.com/JiuChenTian/adblock-rules/main/%E7%99%BD%E5%90%8D%E5%8D%95.txt`

（文件名为中文，上述链接已做 URL 编码，可直接粘贴订阅。）

## 说明

1. 白名单规则（`@@` + `$important`）优先于任何拦截规则，两个列表的订阅顺序不影响结果。
2. `白名单.txt` 不含 anti-AD 自带白名单：若同时订阅 anti-AD 主列表则无影响；
   若仅订阅本仓库两个文件，原被 anti-AD 放行的 109 个域名可能被黑名单拦截，
   出现误杀时可按白名单中的分组格式自行补充放行规则。
3. 黑名单中 8 个追踪/遥测域名（tracking.miui.com 等）经实测拦截会导致相关应用无法打开，
   已在白名单中放行，黑名单中不再拦截（详见黑名单顶部注释）。
