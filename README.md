# 快递物流查询系统（Logistics Tracker）

一个基于 **Python 标准库** 的轻量级快递物流查询系统，**零第三方依赖**（无需 `pip install`），开箱即用。支持多平台物流查询、轨迹可视化、查询历史与后台管理，并可直接打包为群晖 NAS 套件（`.spk`）。

## ✨ 功能特性

- 📦 **多平台物流查询**：支持 UAPI、快递100、快递鸟；未配置任何 Key 时自动使用模拟数据兜底，保证流程可演示
- 🏷️ **快递公司自动识别**：内置 12 家主流快递公司（顺丰/圆通/中通/申通/韵达/EMS/京东/极兔等）单号前缀识别
- 🕒 **物流轨迹可视化**：时间轴展示从揽收到签收的完整轨迹，状态高亮
- 📋 **查询历史**：自动保存，支持回查、删除、清空
- 🔐 **后台管理**：可视化配置各平台 API Key、默认平台、访问口令
- 📱 **手机尾号**：支持收件人手机尾号（顺丰等部分快递公司必需）
- 🌐 **启动自动打开浏览器**
- 🗄️ **群晖套件打包**：一键打包为 `.spk`，支持 DSM 7 的 x86_64 与 armv8 架构

## 🚀 快速开始

### 环境要求

- Python 3.6+（纯标准库，无需安装任何第三方包）

### Windows

双击 `start.bat`（脚本会自动检测 Python，未安装则提示下载地址）。

### Linux / macOS

```bash
chmod +x start.sh
./start.sh
```

### 通用方式

```bash
python server.py
```

启动后访问：

| 页面 | 地址 |
|---|---|
| 查询页 | http://localhost:3000 |
| 后台管理 | http://localhost:3000/admin.html |

## ⚙️ 配置

### 环境变量

| 变量 | 说明 | 默认值 |
|---|---|---|
| `PORT` | 服务端口 | `3000` |
| `LOGISTICS_DATA_DIR` | 数据存储目录 | 项目下 `data/` |
| `AUTO_OPEN` | 启动后是否自动打开浏览器（`0` 关闭） | `1` |
| `LOGISTICS_PROVIDER` | 默认物流平台（`uapis` / `kuaidi100` / `kdniao` / `mock`） | `uapis` |
| `ADMIN_PASSWORD` | 后台管理口令 | 空（免认证） |
| `UAPIS_API_KEY` | UAPI 平台 API Key（可选） | 空 |
| `KUAIDI100_CUSTOMER` | 快递100 公司编号 | 空 |
| `KUAIDI100_KEY` | 快递100 授权密钥 | 空 |
| `KDNIAO_EBUSINESS_ID` | 快递鸟电商 ID | 空 |
| `KDNIAO_APP_KEY` | 快递鸟 AppKey | 空 |

> 配置优先级：**环境变量 > 后台管理保存的配置 > 代码默认值**。

### 物流平台 API Key

两种配置方式：

1. **后台管理页可视化配置**：打开 `/admin.html`，在「UAPI / 快递100 / 快递鸟」卡片中填写并保存（保存后即时生效，Key 不会回显）。
2. **环境变量注入**：部署时通过上述环境变量配置。

> **提示**：UAPI 支持访客模式（无需 Key），但访客额度有限，建议到 [uapis.cn](https://uapis.cn) 注册账号获取 API Key 以获得更高额度与稳定性。

## 🔌 API 接口

| 方法 | 路径 | 说明 |
|---|---|---|
| GET | `/api/companies` | 快递公司列表 |
| POST | `/api/track` | 查询物流（body：`number`、`companyCode`、`phone`） |
| GET | `/api/orders` | 查询历史列表 |
| DELETE | `/api/orders?id=xxx` | 删除单条历史 |
| POST | `/api/orders/clear` | 清空历史 |
| GET | `/api/status` | 系统状态（公开） |
| GET/POST | `/api/admin/config` | 读取/保存后台配置（需口令） |
| POST | `/api/admin/config/reset` | 重置后台配置（需口令） |
| POST | `/api/admin/test` | 测试查询（需口令） |

## 🗄️ 群晖套件打包

```bash
# 1. 打包（生成 logistics-tracker.spk）
python build_spk.py

# 2. 签名（在 Linux 环境或 NAS 上执行，使用 Synology 官方 synosign 工具）
chmod +x sign.sh
./sign.sh logistics-tracker.spk
```

打包产物 `logistics-tracker.spk` 支持 DSM 7 的 x86_64 与 armv8 架构（`build_spk.py` 中 `spk/INFO` 的 `arch` 字段控制，默认 x86_64 22 个架构，可按需拆分）。

> DSM 7.2 起手动安装第三方套件**必须签名**，否则会提示「套件文件格式不正确」。签名请在 Linux 环境或 NAS 上运行 `sign.sh`。

## 📁 目录结构

```
.
├── server.py          # 后端入口（http.server，路由/静态/CORS/口令鉴权）
├── config.py          # 端口、默认平台、数据目录
├── config_store.py    # 运行时配置读写（data/config.json，Key 脱敏）
├── store.py           # 查询历史存储（data/orders.json）
├── providers/         # 多平台适配器
│   ├── uapis.py       #   UAPI（免费，支持访客模式）
│   ├── kuaidi100.py   #   快递100
│   ├── kdniao.py      #   快递鸟
│   ├── mock.py        #   模拟数据兜底
│   ├── companies.py   #   快递公司编码 + 单号识别
│   └── errors.py      #   业务错误
├── public/            # 前端页面（纯 HTML/CSS/JS，无框架）
│   ├── index.html     #   查询页
│   └── admin.html     #   后台管理页
├── data/              # 运行时数据（orders.json / config.json，自动生成）
├── start.bat          # Windows 一键启动
├── start.sh           # Linux/macOS 启动
├── build_spk.py       # 群晖 .spk 打包脚本
├── sign.sh            # 群晖套件签名脚本（synosign）
└── spk/               # 群晖套件构建目录（INFO / scripts / conf / 图标等）
```

## 📄 License

[MIT License](LICENSE)
