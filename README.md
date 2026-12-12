# dsh-gugu-stock · 谷谷股

> 一个 [DeepSeek Harness](https://github.com/deepseek-ai/DeepSeek-Harness) 本机小账本：定时把余额与 Tokens 记进单个 CSV，并在设置页出图。

插件在 DSH 开启时每 15 分钟采样一次，记录 **DS 余额 / WB 积分 / 日 Tokens 消耗** 以及可选的 **阿里云卡券余额**，在「设置 → 谷谷股」生成余额折线图、花费柱状图、消耗累计图。所有数据只保存在本机，不上传。

![Social Preview](./social-preview.png)

![MIT](https://img.shields.io/badge/license-MIT-blue.svg) ![version](https://img.shields.io/badge/version-1.24.7-green.svg)

## 支持的系统

| 系统 | 支持情况 | 说明 |
| --- | --- | --- |
| Windows 10 / 11 | ✅ 已开发并实测 | 唯一经过完整验证的平台 |
| Linux | ⚠️ 未实测 | 出图依赖 Python，打开文件命令按平台分支，未经测试 |
| macOS | ⚠️ 未实测 | 同上 |

**结论：面向 Windows 开发并在 Windows 上验证；Linux / macOS 仅做代码兼容，未经测试。** 插件依赖 DSH 桌面版提供的设置页插槽与本地 webServer 接口，不支持纯网页版 DSH。

## 功能

- **四个数据源**（设置页各自开关）：DS 余额、WB 积分、日 Tokens 消耗、阿里云卡券余额（默认 DS/WB/Tokens 开、阿里云关）。
- **三张图**：
  - **余额折线图**：每日最终余额；每 CSV 行一个节点，只有每天最后一点显示数值；线段按涨跌着色（升红 / 降绿 / 平灰）或按数据源固定色。
  - **花费柱状图**：每天余额下降之和；各来源等宽并排、带花纹区分；Tokens 柱垫在最后。
  - **消耗累计图**：四个数据源的逐日累计曲线；每 CSV 行一个节点，只有每天末点标数字；Tokens 的每日累加值写在横轴下方。
- **一个 CSV、纯追加**：所有数据写在本机唯一 CSV，新采样追加在末尾，从不重写或删除已有行。搬走这一个文件就等于搬走全部数据。
- **设置页四个板块**：①打开文件 ②数据源配置 ③缩放 ④采样间隔；另有主题（明/暗/自动）与颜色来源（增减/数据源）。
- **DSH Go（手机）可用**：Host 工具 `gugu_stock` 提供原生工具卡。

## ⚠️ 关于 WB 积分（务必先读）

「读取 WB 积分」这个功能**依赖第三方插件 `dsh-connect-workbuddy`** 提供的本地数据：

- 本项目**不内置** WorkBuddy 积分的获取逻辑，只是读取 `dsh-connect-workbuddy` 已经写到本机的数据。
- 本项目开发者**不了解、也无法审查 `dsh-connect-workbuddy` 功能的具体实现**，对其正确性、稳定性、合规性**不作任何保证，也不承担任何责任**。
- 该第三方插件本身可能涉及法律、合规或服务条款风险（例如对第三方平台的自动化访问、数据获取方式、账号使用规则等）。**是否安装、使用它，以及由此产生的一切后果，由你自行判断并承担。**
- **未安装 `dsh-connect-workbuddy` 时，打开「读取 WB 积分」不会有任何效果**（不报错，只是该数据源没有数据）。
- 不接受上述风险时，请关闭该开关，或不要安装该第三方插件。

完整条款见文末「免责声明」。

## 安装与更新

### 方式一：快速开始（把这句话发给你的 DSH agent）

```
安装开源插件 github.com/TAOQILA/dsh-gugu-stock 并启用，然后重启 DSH。
```

如果担心插件安全性：

```
审查开源插件 github.com/TAOQILA/dsh-gugu-stock 的安全性。
若其安全可靠：帮我安装并启用；若其安全性存疑：先告诉我原因并询问我是否仍要安装。
```

出图需要本机 **Python 3.10+** 与 matplotlib：

```bash
python -m pip install matplotlib
# Windows 上 python 不可用时：py -3.12 -m pip install matplotlib
```

### 方式二：本地插件安装（开发 / 自用）

1. 克隆本仓库，记下 `dsh-gugu-stock` 目录的绝对路径。
2. 在 DSH 对话里让 agent 用 `plugin_manager` 的 `install_bundle` 安装，`target` 填该**绝对路径**（不要填相对路径）：
   > 用 `plugin_manager` 的 `install_bundle` 安装本地 bundle，target 是 `dsh-gugu-stock` 目录的绝对路径。
3. 宿主代码更新后需重启 DSH；Web 客户端部分由 HMR 自动生效。

### 更新

```
查看开源插件仓库 github.com/TAOQILA/dsh-gugu-stock 确定本地版本是否为最新。
若本地不是最新：帮我更新；若已是最新：无需操作。
```

###（可选）出图 Skill

想直接在会话里说「出谷谷股图」拿到三张图，把本仓库 `skills/gugu-stock-charts/` 整个目录复制到 `~/.dsh/skills/`（Windows：`%USERPROFILE%\.dsh\skills\`）。不装也不影响设置页按钮出图。

## 使用

### 30 秒验证

打开 **设置 → 谷谷股**：

1. 点「**立即采样**」，顶部数值卡出现读数即链路正常；
2. 依次点「**生成 · 余额折线图**」「**生成 · 花费柱状图**」「**生成 · 消耗累计图**」，各自出图即 Python / matplotlib 就绪。

### 设置面板

四个板块（默认收起「配置」块，展开状态刷新后保留）：

- **① 打开文件**：打开 CSV（读写方式）。数据搬迁时**只需搬这一个 CSV**。
- **② 数据源配置**：四个开关（DS 余额 / WB 积分 / Tokens 消耗 / 阿里云卡券）。开启 WB 时显示「正在自动读取 dsh-connect-workbuddy 的数据」提示；开启阿里云才显示四个 credential 输入框（关闭不清除已填内容）。
- **③ 缩放**：DS 100% / WB 3.25% / 阿里云 12.5% / Tokens 每格多少 token（默认 12500000，即每 1250 万 tokens 记 1 格，数值越小柱越高），`▲▼` 调整。
- **④ 采样间隔**：默认 15 分钟，可设 1–1440 分钟。
- 另有主题（明/暗/自动）与颜色来源（增减 / 数据源）。

所有设置落盘到本机 `settings.json`，刷新、重启都不丢。卡片下方「保存到桌面」把当前图复制为 `谷谷股_<类型>_YYYYMMDDhhmmss.png`（同名自动加 -2，不覆盖）。

### 在 DSH Go（手机）里用

中转连接下网页插件界面不可见，但注册了 Host 工具 `gugu_stock`：

```
你：看看谷谷股      → status：DS 余额 + WB 积分 + 日终余额
你：立刻采样一次    → sample
你：生成谷谷股图    → chart：出余额折线图（固定 60 天）
```

### Skill 通道

`~/.dsh/skills/gugu-stock-charts` **完全按面板当前设置出图**（主题、颜色来源、数据源开关、缩放都从 `settings.json` 读，时间窗固定最近 60 天），不接受命令行覆盖。用 skill 出的图与面板点按钮出的图逐字节相同。

## 阿里云卡券：怎么填（默认全空）

插件不预填任何阿里云信息。想记录卡券余额：

1. **建只读子账号**：阿里云 RAM → 用户 → 创建用户，勾「使用永久 AccessKey 访问」、**不**勾「控制台访问」。登录名形如 `xxx@<账号ID>.onaliyun.com`。
2. **只授一条只读权限**：该用户 → 权限管理 → 新增授权 → 账号级别 → 系统策略 → 搜 `BSS` → 勾 **`AliyunBSSReadOnlyAccess`**。不要勾 FullAccess / PowerUser / Administrator。
3. **拿 AccessKey**：该用户 → AccessKey → 创建，记下 ID 与 Secret（Secret 只显示一次）。
4. **填进插件**：设置 → 谷谷股 → 配置 → 打开「读取阿里云卡券」→ 填 RAM 子账号、卡券编号、AccessKey ID、AccessKey Secret → 点「测试连接」，看到券余额即成功。
5. **等采样**：开启后每 15 分钟多写一行 `al` 记录，折线图多一条橙红色线。

说明：

- 走官方 BSS OpenAPI `https://business.aliyuncs.com/`，`Action=QueryCashCoupons`（`Version=2017-12-14`，HMAC-SHA1 签名），只读。
- 只覆盖代金券（CashCoupon），不支持储值卡 / 提货券。
- AK 存在 `%USERPROFILE%\.dsh\.credentials.yaml` 的 refs 段（`ALIYUN_ACCESS_KEY_ID` / `ALIYUN_ACCESS_KEY_SECRET`），**不进 `settings.json`、接口不回显**（只回 `hasAccessKeyId` 与掩码）。
- 报错对照：`aliyun_credentials_missing` / `aliyun_coupon_missing` / `aliyun_api_error`（无 BSS 只读权限）/ `aliyun_coupon_not_found` / `aliyun_network` / `aliyun_bad_payload`。

## 技术说明

### 数据文件

只有一个 CSV：`%USERPROFILE%\.dsh\data\gugu-stock\balances-v2.csv`，表头 `时间,来源,数值`，来源 `ds` / `wb` / `al` / `ut`。**新行追加在末尾，采样只追加、不重写、不删除**。面板设置也随表写在 `#gugu` 行里；搬走这一个文件即搬走全部数据，新机器用「导入 csv 文件」恢复。

### 环境变量

| 变量 | 用途 |
| --- | --- |
| `GUGU_STOCK_DIR` | 覆盖数据目录（默认 `~/.dsh/data/gugu-stock`） |
| `GUGU_PYTHON` | 指定 Python 可执行文件，跳过探测 |
| `GUGU_OPEN_DRY=1` | 只演练打开文件命令（测试用） |

### 开发与验收

```bash
node --check index.js
node --check client.js
py -3.12 -m py_compile scripts/gugu_chart.py
bash acceptance/tests/run_all.sh   # 打印 ALL_P0_PASS
```

单独跑出图脚本（不需要 DSH）：

```bash
py -3.12 scripts/gugu_chart.py --csv ../../acceptance/fixtures/sample60.csv --out ../../acceptance/out/chart-60.png --json
```

## 权限与隐私说明

- **数据**：所有采样数据只写在**本机**单个 CSV，不上传、不遥测。
- **网络**：DS 余额走 DeepSeek 官方接口；阿里云走 BSS OpenAPI；WB 积分数据由 `dsh-connect-workbuddy` 提供（见上）；Tokens 消耗从本机 DSH 会话日志统计。
- **密钥**：阿里云 AK 只写本机 DSH 凭据库，界面只写不回显；`settings.json` 不含密钥。
- **文件访问**：只打开用户点击的 CSV，写图到用户指定的输出路径。

## 免责声明 / Disclaimer

> 安装或使用本插件前请完整阅读。继续使用即视为你已阅读、理解并接受以下全部条款。

**1. 独立项目声明**
本插件（`dsh-gugu-stock`，下称「本项目」）是个人独立开发的第三方工具，与 DeepSeek（深度求索）、WorkBuddy、阿里云（Alibaba Cloud）、`dsh-connect-workbuddy` 等任何公司、产品或项目**均无关联、合作、授权、代理或背书关系**，不代表其官方立场，也未获其审核或认可。

**2. 第三方依赖与法律风险（重点：WorkBuddy 积分）**
- 本项目的「WB 积分」功能**依赖第三方插件 `dsh-connect-workbuddy`** 所提供的本地数据；本项目**不内置、也不实现** WorkBuddy 积分的获取逻辑。
- `dsh-connect-workbuddy` 由第三方独立开发。**本项目开发者对其功能的具体实现不了解、无法审查、也不对其内容、行为、稳定性、数据准确性或合规性作任何保证或承诺。**
- 该第三方插件本身可能存在法律、合规或服务条款方面的风险（包括但不限于对第三方平台的自动化访问、数据获取方式、账号使用规则等）。**是否安装、使用该插件，以及由此产生的一切后果与法律责任，完全由你自行判断并承担。** 本项目开发者**不因你使用 `dsh-connect-workbuddy` 而承担任何直接或间接责任**。
- **未安装 `dsh-connect-workbuddy` 时，「读取 WB 积分」开关不会有任何效果**（不报错，只是该数据源无数据）。若不接受上述风险，请关闭该开关或不要安装该第三方插件。

**3. 数据与账号责任**
本项目读取并保存在本机的第三方服务数据（余额、积分、卡券、Tokens）。你应自行确认该读取与留存符合相应服务（DeepSeek / WorkBuddy / 阿里云等）的服务条款与当地法规；因违反条款或法规产生的后果（账号受限、服务中止、数据丢失等）由使用者自行承担。

**4. 密钥与凭据安全**
阿里云 AK 只保存在本机 DSH 凭据库，界面只写不回显，`settings.json` 不含密钥。请遵循最小权限原则（只建挂 `AliyunBSSReadOnlyAccess` 的只读子账号）、定期轮换、妥善保管，自行承担泄露风险；请勿在共享或公用设备填写密钥。

**5. 商标声明**
DeepSeek、WorkBuddy、阿里云 / Alibaba Cloud 等名称与商标归各自所有者所有。本项目仅在描述性意义上提及，不构成授权或权利主张。

**6. 无担保与责任限制**
本项目按「现状」（AS IS）提供，不附带任何明示或默示担保（适销性、特定用途适用性、准确性、完整性、不侵权等）。开发者不对数据丢失、隐私泄露、图表或数值错误、采样遗漏、服务中断、账号异常，及因使用或无法使用本项目产生的任何直接或间接损失负责。使用风险完全由你承担；若不可接受，请立即停止使用并卸载。

**7. 其他**
本项目不收集、不上传任何数据到作者或第三方服务器，所有数据均留在本机。开发者保留随时修改、暂停或终止本项目的权利，恕不另行通知。本免责声明的解释与适用以开发者所在司法辖区法律为准；任一条款无效不影响其余条款效力。

## License

[MIT](./LICENSE) © TAOQILA
