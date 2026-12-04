# WorldSSP 多赛季成绩看板（2026–2027）

基于 WorldSBK 官方 Pulselive API 构建的 FIM WorldSSP（世界超级运动锦标赛）多赛季单文件静态数据看板，保留 2026 完整赛季并持续追踪 2027 赛季（含 10 月上海国际赛车场收官战）。

- **Google Cloud Run 在线访问**：https://wsbk-ssp-dashboard-719323887242.us-central1.run.app
- **GitHub Pages 在线访问**：https://moonquake2004.github.io/wsbk-ssp-dashboard/
- **Netlify 在线访问**：https://wsbk-ssp-dashboard.netlify.app
- **GitHub 仓库**：https://github.com/moonquake2004/wsbk-ssp-dashboard

## 页面预览

### 赛季概览 & 2026/2027 赛历卡片
![Overview](docs/overview.png)

### Top 5 积分走势 & 双车手 Head-to-Head PK
![Standings](docs/standings.png)

### 厂商 BoP 实战矩阵 & 深度分析榜单
![Analytics](docs/analytics.png)

## 主要功能

- **多赛季卡片切换**：概览页顶部提供 2027 / 2026 年度赛季卡片，支持一键切换查看不同赛季的赛程、积分与历史数据。
- **分站比赛卡片与赛道档案**：展示 12 个分站的赛程时间线、Race 1 / Race 2 冠军、最快圈速、单圈均速、破历年赛道纪录徽章，以及 2023–2026 历史战绩。
- **积分榜、走势图与双车手 PK**：内置纯 SVG Top 5 车手累计积分走势折线图、Head-to-Head 双车手对比、车队积分榜与制造商积分榜。
- **车队专栏**：按车队汇总积分、胜场、领奖台、杆位、极速峰值与退赛率，支持查看车手阵容及分站积分产出。
- **深度分析与专项榜单**：包含厂商 BoP 实战性能矩阵、年度超车王（`Grid → Finish`）、完赛稳定性与发力区间、周六/周日隔夜反弹榜及队友内战榜。
- **官方规则与解读**：按年份梳理 Next Generation 多缸排量标准、BoP 性能平衡机制、周末双正赛赛制与积分规则。
- **快捷交互与导出**：支持 `Cmd/Ctrl + K` 全局搜索、URL Hash 路由、移动端响应式布局、热力图首列吸顶与图例联动，以及 CSV 与赛后战报摘要一键导出。

## 目录结构

```text
.
├── fetch_data.sh       # 从 WSBK 官方 API 拉取指定赛季分站、Superpole 排位与正赛成绩
├── fetch_history.sh    # 拉取 2023–2026 历年赛道冠军与最快圈速缓存
├── build.py            # 聚合 seasons/*.json 与 history_cache.json 生成单文件 index.html
├── auto_update.sh      # 定时检查数据变化并自动重建 index.html（含日志轮转）
├── data.json           # 当前活跃赛季（2027）聚合数据
├── seasons/            # 按年份归档的赛季数据（2026.json、2027.json）
├── history_cache.json  # 历年赛道冠军与最快圈缓存
├── docs/               # README 预览截图
└── index.html          # 构建产物（单文件可独立运行与托管）
```

## 本地更新与构建

```bash
# 拉取当前默认赛季（2027）最新数据
bash fetch_data.sh

# 拉取指定历史赛季归档（例如 2026）
bash fetch_data.sh 2026

# 更新历年赛道战绩缓存
bash fetch_history.sh

# 重建单文件 index.html
python3 build.py
```

---

## English Overview

A zero-dependency, single-file static analytics dashboard for the **FIM Supersport World Championship (WorldSSP)** powered by the official WorldSBK Pulselive API, archiving the full **2026** season and tracking **2027** (including the Shanghai International Circuit season finale).

- **Live Demo (Google Cloud Run)**: https://wsbk-ssp-dashboard-719323887242.us-central1.run.app
- **Live Demo (GitHub Pages)**: https://moonquake2004.github.io/wsbk-ssp-dashboard/
- **Live Demo (Netlify)**: https://wsbk-ssp-dashboard.netlify.app

### Highlights
- **Multi-Season Cards**: Switch seamlessly between 2027 and 2026 with season summary cards, 12-round progress timelines, and track history (2023–2026).
- **SVG Points Progression & Rider PK**: Pure-SVG cumulative points chart for the Top 5 riders plus side-by-side Head-to-Head rider comparison.
- **Manufacturer BoP & Deep Analytics**: Top speed vs. grid/finish averages, DNF rates, Overtake King (`Grid → Finish`), Saturday vs. Sunday delta, and Teammate H2H.
- **Team Hub & Official Regulations**: Dedicated team cards & roster breakdown, plus Next Generation BoP & sporting regulation guides for 2026 and 2027.
- **Command Palette & Exports**: `Cmd/Ctrl + K` quick search, hash routing, responsive mobile layout, CSV exports, and one-click race recap copy.
