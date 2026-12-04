#!/usr/bin/env python3
"""
WSBK WorldSSP 多赛季单文件 HTML 看板构建器
读取 seasons/*.json 与 data.json -> 计算各赛季衍生统计 -> 内联数据生成 index.html
包含：多赛季卡片、Superpole发车位与净超车、极速榜、纯SVG积分走势、车队榜、跨赛季对比与PK、
      热力图吸顶与图例联动、Cmd+K快捷面板、官方规则与解读专页
"""
import glob
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
POINTS_SCALE = [25, 20, 16, 13, 11, 10, 9, 8, 7, 6, 5, 4, 3, 2, 1]

FLAGS = {
    "ESP": "🇪🇸", "FRA": "🇫🇷", "GBR": "🇬🇧", "GER": "🇩🇪", "ITA": "🇮🇹", "AUS": "🇦🇺",
    "USA": "🇺🇸", "JPN": "🇯🇵", "TUR": "🇹🇷", "NED": "🇳🇱", "POR": "🇵🇹", "CZE": "🇨🇿",
    "SUI": "🇨🇭", "AUT": "🇦🇹", "BEL": "🇧🇪", "IRL": "🇮🇪", "BRA": "🇧🇷", "ARG": "🇦🇷",
    "THA": "🇹🇭", "INA": "🇮🇩", "MAL": "🇲🇾", "CAN": "🇨🇦", "RSA": "🇿🇦", "SWE": "🇸🇪",
    "NOR": "🇳🇴", "FIN": "🇫🇮", "DEN": "🇩🇰", "POL": "🇵🇱", "HUN": "🇭🇺", "CRO": "🇭🇷",
    "SVN": "🇸🇮", "SVK": "🇸🇰", "EST": "🇪🇪", "LAT": "🇱🇻", "LTU": "🇱🇹", "BUL": "🇧🇬",
    "ROU": "🇷🇴", "GRE": "🇬🇷", "UKR": "🇺🇦", "RUS": "🇷🇺", "CHN": "🇨🇳", "HKG": "🇭🇰",
    "TPE": "🇹🇼", "KOR": "🇰🇷", "UAE": "🇦🇪", "KSA": "🇸🇦", "QAT": "🇶🇦",
    "NZL": "🇳🇿", "IND": "🇮🇳", "COL": "🇨🇴", "MEX": "🇲🇽", "AND": "🇦🇩", "MON": "🇲🇨",
}

REGULATIONS = {
    "2026": {
        "title": "2026 WorldSSP 官方规则与技术解读",
        "subtitle": "Next Generation 平衡体系成熟期 · 赛程与重启程序全面对齐 MotoGP",
        "highlights": [
            {"tag": "下级组别升级", "title": "WorldSPB 正式取代 WorldSSP300", "desc": "2026 年起原 WorldSSP300 升级为 FIM World Sportbike (WorldSPB)，采用约 90hp 等效平衡窗口，为 WorldSSP 输送更贴近中量级车型的青训车手。"},
            {"tag": "竞赛程序微调", "title": "红旗重启与发车程序向 MotoGP 对齐", "desc": "进一步细化套圈车手在红旗重启中的站位与 5 分钟发车准备板流程；正赛依然保持周六 Race 1、周日 Race 2 双正赛制。"},
            {"tag": "中国品牌崛起", "title": "张雪机车与钱江同台竞技", "desc": "Next Generation 多缸平衡框架下，ZXMOTO 820RR-RS 与 QJ Motor SRK800RS 同场对抗传统欧日厂商，ZXMOTO 全年斩获厂商榜季军。"},
        ],
        "format": [
            {"step": "周五 / 周六上午", "name": "自由练习 (FP1 / FP2)", "desc": "车手与车队调试悬挂、齿比及 BoP 限流/扭矩映射设定，不计入正式发车顺位。"},
            {"step": "周六上午", "name": "Tissot Superpole 排位赛 (15分钟)", "desc": "单节 15 分钟冲刺排位，直接决定周六 Race 1 与周日 Race 2 两场正赛的发车格（WorldSSP 不设冲刺短途赛）。"},
            {"step": "周六 / 周日下午", "name": "Race 1 & Race 2 双正赛", "desc": "两场均为完整赛程正赛，各取前 15 名发放标准积分；制造商积分每场仅计入该品牌完赛名次最高的 1 名车手。"},
        ],
        "tech_classes": [
            {"layout": "直列/V型四缸", "disp": "400cc – 800cc", "models": "Honda CBR600RR, Kawasaki ZX-6R (636), QJ Motor SRK800RS", "note": "高转四缸代表，依靠极速与尾段动力输出"},
            {"layout": "直列三缸", "disp": "500cc – 900cc", "models": "Yamaha YZF-R9, Triumph 765 RS, MV Agusta F3 800, ZXMOTO 820RR-RS", "note": "兼顾中低扭出弯与高转延展，2026 主力阵营"},
            {"layout": "V型/并列双缸", "disp": "600cc – 990cc", "models": "Ducati Panigale V2", "note": "低扭爆发力强，通过电子节气门扭矩图与转速上限平衡"},
        ],
        "bop": [
            "动态转速上限 (Rev Limit) 与电子节气门扭矩限制图 (Torque-Limited Mapping)",
            "车手 + 赛车装备最低联合总重限制 (Minimum Combined Weight)",
            "赛季初冻结的合规竞赛改装件清单 (Eligible Parts List) 与特许升级部件 (Concession Parts)",
        ],
    },
    "2027": {
        "title": "2027 WorldSSP 官方规则与前瞻解读",
        "subtitle": "动力平衡窗口再收紧 · 12 站赛程首度落地上海国际赛车场收官",
        "highlights": [
            {"tag": "BoP 平衡收紧", "title": "大排量中量级动力窗口瞄准 ~135hp 等效上限", "desc": "针对 800-990cc 级别中量级双缸/三缸赛车，FIM 2027 平衡算法进一步收紧峰值动力输出，缩小不同气缸构型在长直道与弯道间的差距。"},
            {"tag": "动态监管升级", "title": "Phase 2 同质化认证与动态转速窗口", "desc": "严格执行 FIM Phase 2 量产车认证，未达量产或结构合规标准的车型将被暂停参赛；配合每两站评估一次的转速/平衡调整机制。"},
            {"tag": "中国收官战", "title": "10 月 29-31 日上海国际赛车场压轴", "desc": "2027 赛历共 12 站，2 月 19 日菲利普岛揭幕，新增西班牙瓦伦西亚站，并在第 12 站上海国际赛车场举行年度收官决战。"},
        ],
        "format": [
            {"step": "周五 / 周六上午", "name": "自由练习 (FP)", "desc": "各分站针对新路面与气候条件（含瓦伦西亚与上海新站）进行基础设定与轮胎耐久测试。"},
            {"step": "周六上午", "name": "Tissot Superpole 排位赛 (15分钟)", "desc": "延续单节 15 分钟经典排位，单圈成绩同时锁定 Race 1 与 Race 2 的发车顺位。"},
            {"step": "周六 / 周日下午", "name": "Race 1 & Race 2 双正赛", "desc": "两回合完整正赛制不变，前 15 名按 25-20-16-13-11-10-9-8-7-6-5-4-3-2-1 计分，红旗重启延续 MotoGP 对齐标准。"},
        ],
        "tech_classes": [
            {"layout": "四缸阵营", "disp": "400cc – 800cc", "models": "Kawasaki ZX-6R, Honda CBR600RR, QJ Motor SRK800RS", "note": "延续 600-800cc 四缸认证窗口"},
            {"layout": "三缸阵营", "disp": "500cc – 900cc", "models": "Yamaha YZF-R9, Triumph 765 RS, ZXMOTO 820RR-RS, MV Agusta F3 800", "note": "卫冕厂商雅马哈与张雪机车主力架构"},
            {"layout": "双缸阵营", "disp": "600cc – 990cc", "models": "Ducati Panigale V2（及潜在 KTM 990 RC R 等新认证车型）", "note": "受 2027 等效功率上限与扭矩图重点平衡"},
        ],
        "bop": [
            "更严格的 FIM Phase 2 量产车认证审查（未合规车型可被暂停积分资格）",
            "围绕约 135hp 等效基准线的扭矩限制图 + 每两站复核一次的转速平衡窗口",
            "与 WorldSBK 2027 技术路线图接轨：更严苛的噪音控制、可持续燃油及成本上限",
        ],
    },
}


def _decode_hist_time(v):
    if v is None:
        return None
    try:
        s = str(int(v))
    except (ValueError, TypeError):
        return None
    if len(s) < 4:
        return int(s)
    ms = int(s[-3:])
    secs = int(s[-5:-3])
    mins = int(s[:-5]) if len(s) > 5 else 0
    return mins * 60000 + secs * 1000 + ms


def load_history():
    hist_path = os.path.join(HERE, "history_cache.json")
    if not os.path.exists(hist_path):
        return {}
    try:
        raw_hist = json.load(open(hist_path, encoding="utf-8"))
        for cid, years in raw_hist.items():
            for yr, races in years.items():
                for race in races:
                    if "fl_ms" in race:
                        race["fl_ms"] = _decode_hist_time(race["fl_ms"])
        return raw_hist
    except Exception:
        return {}


def _effective_status(round_id, api_status, races):
    if api_status == "FINISHED":
        return "FINISHED"
    if api_status == "NOT-STARTED":
        return "NOT-STARTED"
    rcs = [r for r in races if r.get("round") == round_id]
    if not rcs:
        return api_status
    rc2 = next((r for r in rcs if r.get("race") == "RC2"), None)
    finished_any = any(
        (res.get("status") == "Classified") or res.get("pos")
        for r in rcs for res in r.get("results", [])
    )
    if rc2 and finished_any:
        return "FINISHED"
    return api_status


def _mot_brand(motorcycle):
    if not motorcycle:
        return ""
    m = motorcycle.lower()
    if "ducati" in m:
        return "Ducati"
    if "yamaha" in m:
        return "Yamaha"
    if "triumph" in m:
        return "Triumph"
    if "kawasaki" in m or "zx-6" in m or "ninja" in m:
        return "Kawasaki"
    if "honda" in m:
        return "Honda"
    if "qj motor" in m or "qjmoto" in m:
        return "QJ Motor"
    if "zxmoto" in m:
        return "ZXMOTO"
    if "mv agusta" in m:
        return "MV Agusta"
    return motorcycle


def build_season_payload(raw):
    """将单个赛季的原始 JSON 聚合为前端轻量结构（含极速、发车位、车队榜与积分走势）。"""
    season = raw["season"]
    rounds = raw.get("rounds", {})
    round_order = raw.get("round_order", [])
    riders = {k: dict(v) for k, v in raw.get("riders", {}).items()}
    races = raw.get("races", [])
    standings = raw.get("standings", [])
    standings_mfr = raw.get("manufacturer_standings", [])
    circuits = raw.get("circuits", {})

    rider_stats = {
        rid: {
            "id": rid, "races_started": 0, "finishes": [],
            "podiums": 0, "wins": 0, "p2": 0, "p3": 0,
            "poles": 0, "poles_fl": 0, "dnf": 0, "best_finish": 99,
            "total_time_ms": 0, "calc_points": 0,
            "fl_total_ms": 0, "fl_count": 0, "fastest_fl_ms": 99999999,
            "max_speed": 0, "pole_rounds": set(),
        }
        for rid in riders
    }

    team_agg = {}
    race_fastest = {}
    round_pts = {rd: {} for rd in round_order}

    for race in races:
        rk = f"{race['round']}_{race['race']}"
        fl_list = [(r["fastest_lap_ms"], r) for r in race.get("results", []) if r.get("fastest_lap_ms")]
        if fl_list:
            fl_list.sort(key=lambda x: x[0])
            race_fastest[rk] = fl_list[0]

        for res in race.get("results", []):
            rid = res["rider_id"]
            if rid not in rider_stats:
                continue
            s = rider_stats[rid]
            pos = res.get("pos")
            grid = res.get("grid")
            status = res.get("status", "")
            fl = res.get("fastest_lap_ms")
            spd = res.get("top_speed") or 0
            team_name = res.get("team", "") or ""

            s["races_started"] += 1
            if grid == 1 and race["round"] not in s["pole_rounds"]:
                s["pole_rounds"].add(race["round"])
                s["poles"] += 1
            if spd and spd > s["max_speed"]:
                s["max_speed"] = spd

            pts_earned = POINTS_SCALE[pos - 1] if (pos is not None and 1 <= pos <= 15) else 0
            round_pts.setdefault(race["round"], {})
            round_pts[race["round"]][rid] = round_pts[race["round"]].get(rid, 0) + pts_earned

            s["finishes"].append({
                "round": race["round"], "race": race["race"], "rk": rk,
                "pos": pos, "grid": grid, "status": status, "fastest_lap_ms": fl,
                "top_speed": spd, "time_ms": res.get("time_ms"), "date": race.get("date", ""),
            })
            if pos is not None:
                if pos == 1:
                    s["wins"] += 1
                    s["podiums"] += 1
                elif pos == 2:
                    s["p2"] += 1
                    s["podiums"] += 1
                elif pos == 3:
                    s["p3"] += 1
                    s["podiums"] += 1
                s["calc_points"] += pts_earned
                if pos < s["best_finish"]:
                    s["best_finish"] = pos
            if res.get("fastest_lap_pos") == 1:
                s["poles_fl"] += 1
            if fl:
                s["fl_total_ms"] += fl
                s["fl_count"] += 1
                if fl < s["fastest_fl_ms"]:
                    s["fastest_fl_ms"] = fl
            if status != "Classified":
                s["dnf"] += 1
            if res.get("time_ms") and status == "Classified":
                s["total_time_ms"] += res["time_ms"]

            if team_name:
                ta = team_agg.setdefault(team_name, {
                    "name": team_name, "motorcycle": res.get("motorcycle", ""),
                    "points": 0, "wins": 0, "podiums": 0, "starts": 0,
                    "dnf": 0, "fl": 0, "max_speed": 0, "positions": [],
                    "pole_rounds": set(), "riders": {}, "round_pts": {},
                })
                ta["points"] += pts_earned
                ta["starts"] += 1
                if pos == 1:
                    ta["wins"] += 1
                if pos in (1, 2, 3):
                    ta["podiums"] += 1
                if status != "Classified":
                    ta["dnf"] += 1
                elif pos:
                    ta["positions"].append(pos)
                if res.get("fastest_lap_pos") == 1:
                    ta["fl"] += 1
                if grid == 1:
                    ta["pole_rounds"].add(race["round"])
                if spd and spd > ta["max_speed"]:
                    ta["max_speed"] = spd
                ta["round_pts"][race["round"]] = ta["round_pts"].get(race["round"], 0) + pts_earned
                if not ta["motorcycle"] and res.get("motorcycle"):
                    ta["motorcycle"] = res.get("motorcycle", "")
                tr = ta["riders"].setdefault(rid, {
                    "id": rid, "name": riders.get(rid, {}).get("full_name", "?"),
                    "num": res.get("number"), "country": riders.get(rid, {}).get("country", ""),
                    "points": 0, "wins": 0, "podiums": 0, "starts": 0,
                })
                tr["points"] += pts_earned
                tr["starts"] += 1
                if pos == 1:
                    tr["wins"] += 1
                if pos in (1, 2, 3):
                    tr["podiums"] += 1

    for s in rider_stats.values():
        ok = [f["pos"] for f in s["finishes"] if f["status"] == "Classified" and f["pos"]]
        s["avg_pos"] = round(sum(ok) / len(ok), 2) if ok else 0
        s["finishes_ok"] = len(ok)
        s["avg_fl_ms"] = round(s["fl_total_ms"] / s["fl_count"], 0) if s["fl_count"] else 0
        s.pop("pole_rounds", None)

    official_pts = {st["rider_id"]: st.get("points", 0) for st in standings if st.get("rider_id")}
    for rid, ri in riders.items():
        ri["points"] = official_pts.get(rid, 0)
        ri.update(rider_stats.get(rid, {}))

    riders_sorted = sorted(riders.values(), key=lambda r: (r.get("points", 0), r.get("wins", 0)), reverse=True)
    front_riders = [{
        "id": ri["id"], "num": ri.get("number"), "name": ri.get("full_name", ""),
        "country": ri.get("country", ""),
        "team": ri.get("team", ""), "motorcycle": ri.get("motorcycle", ""),
        "points": ri.get("points", 0), "calc_pts": ri.get("calc_points", 0),
        "starts": ri.get("races_started", 0), "wins": ri.get("wins", 0),
        "podiums": ri.get("podiums", 0), "p2": ri.get("p2", 0), "p3": ri.get("p3", 0),
        "poles": ri.get("poles", 0), "fl": ri.get("poles_fl", 0), "dnf": ri.get("dnf", 0),
        "max_speed": ri.get("max_speed", 0),
        "best": ri.get("best_finish", 99) if ri.get("best_finish", 99) != 99 else 0,
        "avg_pos": ri.get("avg_pos", 0), "finishes_ok": ri.get("finishes_ok", 0),
        "fastest_fl": ri.get("fastest_fl_ms", 0) if ri.get("fastest_fl_ms", 99999999) != 99999999 else 0,
        "per_race": {
            f["rk"]: {"pos": f["pos"], "grid": f.get("grid"), "status": f["status"]}
            for f in ri.get("finishes", [])
        },
    } for ri in riders_sorted]

    # Top 5 车手累计积分走势
    top5_ids = [r["id"] for r in front_riders[:5]]
    progression = []
    if top5_ids and races:
        for rid in top5_ids:
            cum = 0
            pts_series = []
            for rd in round_order:
                cum += round_pts.get(rd, {}).get(rid, 0)
                pts_series.append(cum)
            ri = riders.get(rid, {})
            progression.append({
                "id": rid, "name": ri.get("full_name", ""), "num": ri.get("number"),
                "motorcycle": ri.get("motorcycle", ""), "series": pts_series,
            })

    front_races = []
    for race in races:
        rk = f"{race['round']}_{race['race']}"
        rd = rounds.get(race["round"], {})
        fl = race_fastest.get(rk)
        first_time = race["results"][0].get("time_ms") if race.get("results") else None
        spds = [(r.get("top_speed") or 0, r) for r in race.get("results", []) if r.get("top_speed")]
        spds.sort(key=lambda x: x[0], reverse=True)
        top_spd = spds[0] if spds else None
        front_races.append({
            "rk": rk, "round": race["round"],
            "round_name": rd.get("name", ""), "circuit": rd.get("circuit", ""),
            "country": rd.get("country", ""), "date": race.get("date", ""), "race": race["race"],
            "fastest_lap_ms": fl[0] if fl else 0,
            "fastest_lap_rider": riders.get(fl[1]["rider_id"], {}).get("full_name", "") if fl else "",
            "top_speed": top_spd[0] if top_spd else 0,
            "top_speed_rider": riders.get(top_spd[1]["rider_id"], {}).get("full_name", "") if top_spd else "",
            "results": [{
                "pos": r.get("pos"), "grid": r.get("grid"),
                "gain": (r.get("grid") - r.get("pos")) if (r.get("grid") and r.get("pos")) else None,
                "num": r.get("number"),
                "name": riders.get(r["rider_id"], {}).get("full_name", "?"),
                "country": riders.get(r["rider_id"], {}).get("country", ""),
                "id": r["rider_id"], "team": r.get("team", ""),
                "motorcycle": r.get("motorcycle", ""),
                "laps": r.get("laps"), "status": r.get("status"),
                "top_speed": r.get("top_speed"),
                "time_ms": r.get("time_ms"),
                "gap_ms": (r.get("time_ms") or 0) - first_time if r.get("time_ms") and first_time else None,
                "fl_ms": r.get("fastest_lap_ms"), "fl_pos": r.get("fastest_lap_pos"),
            } for r in race.get("results", [])],
        })

    front_manufacturers = [{
        "pos": m.get("pos"), "name": m.get("name", ""),
        "manufacturer_id": m.get("manufacturer_id", ""),
        "points": m.get("points", 0),
    } for m in standings_mfr]

    team_standings = sorted(
        [{
            "name": t["name"], "motorcycle": t["motorcycle"],
            "points": t["points"], "wins": t["wins"], "podiums": t["podiums"],
            "starts": t["starts"], "poles": len(t["pole_rounds"]), "fl": t["fl"],
            "dnf": t["dnf"],
            "dnf_rate": round(t["dnf"] * 100 / t["starts"], 1) if t["starts"] else 0,
            "max_speed": round(t["max_speed"], 1) if t["max_speed"] else 0,
            "avg_pos": round(sum(t["positions"]) / len(t["positions"]), 1) if t["positions"] else 0,
            "riders_count": len(t["riders"]),
            "roster": sorted(t["riders"].values(), key=lambda x: (x["points"], x["wins"]), reverse=True),
            "round_pts": [t["round_pts"].get(rd, 0) for rd in round_order],
        } for t in team_agg.values()],
        key=lambda x: (x["points"], x["wins"]), reverse=True,
    )

    effective_rounds = {
        k: {**v, "status": _effective_status(k, v.get("status", ""), races)}
        for k, v in rounds.items()
    }

    # ===== 深度分析: 厂商 BoP 矩阵 / 专项荣誉 / 队友内战 / 周六vs周日 / 赛道纪录 =====
    mfr_agg = {}
    team_pairs = {}
    rider_extra = {rid: {"gains": [], "grids": [], "rc1": [], "rc2": [], "fl_ratios": [], "top10": 0} for rid in riders}
    best_comeback = None

    for race in races:
        rd_id = race["round"]
        rt = race["race"]
        max_laps = max((r.get("laps") or 0 for r in race.get("results", [])), default=0)
        by_team = {}
        race_brand_best = {}
        for res in race.get("results", []):
            rid = res["rider_id"]
            pos = res.get("pos")
            grid = res.get("grid")
            status = res.get("status", "")
            spd = res.get("top_speed") or 0
            brand = _mot_brand(res.get("motorcycle", ""))
            tm = res.get("team", "") or ""
            if tm:
                by_team.setdefault(tm, []).append(res)

            if rid in rider_extra:
                rx = rider_extra[rid]
                if grid:
                    rx["grids"].append(grid)
                if status == "Classified" and pos:
                    if pos <= 10:
                        rx["top10"] += 1
                    if rt == "RC1":
                        rx["rc1"].append(pos)
                    elif rt == "RC2":
                        rx["rc2"].append(pos)
                    if grid:
                        g = grid - pos
                        rx["gains"].append(g)
                        if best_comeback is None or g > best_comeback["gain"]:
                            best_comeback = {
                                "rider_id": rid, "name": riders.get(rid, {}).get("full_name", ""),
                                "country": riders.get(rid, {}).get("country", ""),
                                "round": rd_id, "race": rt, "grid": grid, "pos": pos, "gain": g,
                            }
                fl_no = res.get("fastest_lap_no") or 0
                if fl_no and max_laps > 0:
                    rx["fl_ratios"].append(fl_no / max_laps)

            if brand:
                ma = mfr_agg.setdefault(brand, {
                    "name": brand, "riders": set(), "teams": set(), "models": set(),
                    "starts": 0, "wins": 0, "podiums": 0, "fl": 0,
                    "poles": set(), "grids": [], "positions": [], "speeds": [], "max_speed": 0, "dnf": 0,
                    "round_pts": {},
                })
                ma["riders"].add(rid)
                if tm:
                    ma["teams"].add(tm)
                if res.get("motorcycle"):
                    ma["models"].add(res.get("motorcycle"))
                ma["starts"] += 1
                if pos == 1:
                    ma["wins"] += 1
                if pos in (1, 2, 3):
                    ma["podiums"] += 1
                if res.get("fastest_lap_pos") == 1:
                    ma["fl"] += 1
                if grid == 1:
                    ma["poles"].add(rd_id)
                if grid:
                    ma["grids"].append(grid)
                if status == "Classified" and pos:
                    ma["positions"].append(pos)
                    if 1 <= pos <= 15:
                        pts_b = POINTS_SCALE[pos - 1]
                        if pts_b > race_brand_best.get(brand, 0):
                            race_brand_best[brand] = pts_b
                if spd:
                    ma["speeds"].append(spd)
                    if spd > ma["max_speed"]:
                        ma["max_speed"] = spd
                if status != "Classified":
                    ma["dnf"] += 1

        for b_name, b_pts in race_brand_best.items():
            mfr_agg[b_name]["round_pts"][rd_id] = mfr_agg[b_name]["round_pts"].get(rd_id, 0) + b_pts

        # 队友内战统计 (同队同场 >=2 人)
        for tm, entries in by_team.items():
            if len(entries) < 2:
                continue
            entries_sorted = sorted(entries, key=lambda x: x.get("pos") or 999)
            for i in range(len(entries_sorted)):
                for j in range(i + 1, len(entries_sorted)):
                    a, b = entries_sorted[i], entries_sorted[j]
                    ra, rb = a["rider_id"], b["rider_id"]
                    key = (tm, min(ra, rb), max(ra, rb))
                    tp = team_pairs.setdefault(key, {
                        "team": tm, "motorcycle": a.get("motorcycle") or b.get("motorcycle") or "",
                        "r1": min(ra, rb), "r2": max(ra, rb),
                        "race_1": 0, "race_2": 0, "sp_1": 0, "sp_2": 0, "rounds_sp": set(),
                    })
                    pa, pb = a.get("pos"), b.get("pos")
                    if pa and pb and pa != pb:
                        winner = ra if pa < pb else rb
                        if winner == tp["r1"]:
                            tp["race_1"] += 1
                        else:
                            tp["race_2"] += 1
                    ga, gb = a.get("grid"), b.get("grid")
                    if ga and gb and ga != gb and rd_id not in tp["rounds_sp"]:
                        tp["rounds_sp"].add(rd_id)
                        sp_w = ra if ga < gb else rb
                        if sp_w == tp["r1"]:
                            tp["sp_1"] += 1
                        else:
                            tp["sp_2"] += 1

    mfr_official = {_mot_brand(m["name"]) or m["name"]: m for m in front_manufacturers}
    mfr_matrix = sorted([{
        "name": m["name"],
        "pos": mfr_official.get(m["name"], {}).get("pos"),
        "points": mfr_official.get(m["name"], {}).get("points", 0),
        "models": sorted(m["models"]),
        "teams": sorted(m["teams"]),
        "teams_count": len(m["teams"]),
        "riders_count": len(m["riders"]), "starts": m["starts"],
        "wins": m["wins"], "podiums": m["podiums"], "poles": len(m["poles"]), "fl": m["fl"],
        "avg_grid": round(sum(m["grids"]) / len(m["grids"]), 1) if m["grids"] else 0,
        "avg_pos": round(sum(m["positions"]) / len(m["positions"]), 1) if m["positions"] else 0,
        "avg_speed": round(sum(m["speeds"]) / len(m["speeds"]), 1) if m["speeds"] else 0,
        "max_speed": round(m["max_speed"], 1) if m["max_speed"] else 0,
        "dnf": m["dnf"],
        "dnf_rate": round(m["dnf"] * 100 / m["starts"], 1) if m["starts"] else 0,
        "round_pts": [m["round_pts"].get(rd, 0) for rd in round_order],
        "top_riders": [
            {"id": r["id"], "name": r["name"], "num": r["num"], "country": r["country"], "points": r["points"], "wins": r["wins"], "podiums": r["podiums"]}
            for r in front_riders if _mot_brand(r.get("motorcycle", "")) == m["name"]
        ][:6],
    } for m in mfr_agg.values()], key=lambda x: (x["points"], x["wins"], x["podiums"]), reverse=True)

    teammate_h2h = []
    for tp in team_pairs.values():
        total = tp["race_1"] + tp["race_2"]
        if total < 4:
            continue
        r1i = riders.get(tp["r1"], {})
        r2i = riders.get(tp["r2"], {})
        teammate_h2h.append({
            "team": tp["team"], "motorcycle": tp["motorcycle"],
            "r1_id": tp["r1"], "r1_name": r1i.get("full_name", ""), "r1_num": r1i.get("number"), "r1_country": r1i.get("country", ""),
            "r2_id": tp["r2"], "r2_name": r2i.get("full_name", ""), "r2_num": r2i.get("number"), "r2_country": r2i.get("country", ""),
            "race_1": tp["race_1"], "race_2": tp["race_2"],
            "sp_1": tp["sp_1"], "sp_2": tp["sp_2"], "total": total,
        })
    teammate_h2h.sort(key=lambda x: (x["total"], max(x["race_1"], x["race_2"])), reverse=True)

    overtake_leaders = []
    consistency_leaders = []
    rc1_vs_rc2 = []
    for ri in riders_sorted:
        rid = ri["id"]
        rx = rider_extra.get(rid, {})
        starts = ri.get("races_started", 0)
        if rx.get("gains"):
            overtake_leaders.append({
                "id": rid, "name": ri.get("full_name", ""), "num": ri.get("number"), "country": ri.get("country", ""),
                "motorcycle": ri.get("motorcycle", ""), "net_gain": sum(rx["gains"]),
                "avg_grid": round(sum(rx["grids"]) / len(rx["grids"]), 1) if rx["grids"] else 0,
                "avg_pos": ri.get("avg_pos", 0),
            })
        if starts >= 6:
            finish_rate = round(ri.get("finishes_ok", 0) * 100 / starts, 1)
            avg_fl_ratio = round(sum(rx["fl_ratios"]) * 100 / len(rx["fl_ratios"]), 0) if rx["fl_ratios"] else 0
            consistency_leaders.append({
                "id": rid, "name": ri.get("full_name", ""), "num": ri.get("number"), "country": ri.get("country", ""),
                "starts": starts, "dnf": ri.get("dnf", 0), "finish_rate": finish_rate,
                "top10": rx.get("top10", 0), "avg_pos": ri.get("avg_pos", 0), "fl_lap_pct": avg_fl_ratio,
            })
        if len(rx.get("rc1", [])) >= 4 and len(rx.get("rc2", [])) >= 4:
            a1 = round(sum(rx["rc1"]) / len(rx["rc1"]), 2)
            a2 = round(sum(rx["rc2"]) / len(rx["rc2"]), 2)
            rc1_vs_rc2.append({
                "id": rid, "name": ri.get("full_name", ""), "num": ri.get("number"), "country": ri.get("country", ""),
                "avg_rc1": a1, "avg_rc2": a2, "delta": round(a1 - a2, 2),
            })

    overtake_leaders.sort(key=lambda x: x["net_gain"], reverse=True)
    consistency_leaders.sort(key=lambda x: (x["finish_rate"], -x["avg_pos"]), reverse=True)
    rc1_vs_rc2.sort(key=lambda x: x["delta"], reverse=True)

    return {
        "season": season,
        "generated": raw.get("generated_at", ""),
        "round_order": round_order,
        "rounds": {
            k: {
                "name": v["name"], "circuit": v["circuit"], "country": v["country"],
                "date": v["start_date"], "end_date": v["end_date"],
                "status": v["status"], "circuit_id": v.get("circuit_id", ""),
                "sequence_order": v.get("sequence_order", 0),
            }
            for k, v in effective_rounds.items()
        },
        "riders": front_riders,
        "races": front_races,
        "manufacturers": front_manufacturers,
        "teams": team_standings,
        "progression": progression,
        "mfr_matrix": mfr_matrix,
        "teammate_h2h": teammate_h2h[:12],
        "awards": {
            "overtake": overtake_leaders[:10],
            "best_comeback": best_comeback,
            "consistency": consistency_leaders[:10],
            "rc1_vs_rc2": rc1_vs_rc2[:10],
        },
        "circuits": {
            cid: {
                "name": c.get("name", ""), "locality": c.get("locality", ""),
                "country": c.get("country", ""), "length_m": c.get("length_m", 0),
            }
            for cid, c in circuits.items()
        },
        "total_riders": len(riders),
        "total_races": len(races),
        "total_rounds": len(round_order),
        "total_rounds_done": sum(1 for v in effective_rounds.values() if v.get("status") == "FINISHED"),
    }


def load_all_seasons():
    seasons_raw = {}
    for p in sorted(glob.glob(os.path.join(HERE, "seasons", "*.json"))):
        try:
            d = json.load(open(p, encoding="utf-8"))
            seasons_raw[str(d["season"])] = d
        except Exception as e:
            print(f"⚠️ 跳过异常赛季文件 {p}: {e}")

    data_path = os.path.join(HERE, "data.json")
    active_season = None
    if os.path.exists(data_path):
        d = json.load(open(data_path, encoding="utf-8"))
        active_season = str(d["season"])
        seasons_raw[active_season] = d

    season_order = sorted(seasons_raw.keys(), key=lambda x: int(x), reverse=True)
    if not active_season and season_order:
        active_season = season_order[0]

    seasons_payload = {yr: build_season_payload(seasons_raw[yr]) for yr in season_order}
    return season_order, active_season, seasons_payload


HISTORY = load_history()
SEASON_ORDER, ACTIVE_SEASON, SEASONS_PAYLOAD = load_all_seasons()
ACTIVE_GENERATED = SEASONS_PAYLOAD.get(ACTIVE_SEASON, {}).get("generated", "")

BUNDLE = {
    "active_season": ACTIVE_SEASON,
    "season_order": SEASON_ORDER,
    "seasons": SEASONS_PAYLOAD,
    "history": HISTORY,
    "regulations": REGULATIONS,
    "generated": ACTIVE_GENERATED,
}

BUNDLE_JSON = json.dumps(BUNDLE, ensure_ascii=False, separators=(",", ":"))

HTML = r"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>WorldSSP __SEASON__ · 多赛季成绩看板</title>
<style>
  :root {
    --bg: #050507;
    --bg-soft: #0b0c10;
    --card: #15161a;
    --card-2: #1e2026;
    --sep: rgba(255,255,255,0.09);
    --sep-strong: rgba(255,255,255,0.16);
    --label: #f5f5f7;
    --sec: #98989f;
    --sec2: #63636a;
    --accent: #ff9f0a;
    --gold: #ffd60a;
    --silver: #d4d4d8;
    --bronze: #cd7f32;
    --danger: #ff453a;
    --green: #30d158;
    --blue: #0a84ff;
    --ssp: #007a1f;
    --ssp-bright: #34c759;
    --bp-highlight: inset 0 1px 0 rgba(255,255,255,0.05);
    font-family: -apple-system, BlinkMacSystemFont, "SF Pro Display", "SF Pro Text",
                 "Helvetica Neue", "PingFang SC", "Microsoft YaHei", sans-serif;
  }
  * { margin:0; padding:0; box-sizing:border-box; }
  html { background:var(--bg); }
  body { background:var(--bg); color:var(--label); -webkit-font-smoothing:antialiased; font-size:14px; line-height:1.4; overflow:hidden; font-variant-numeric:tabular-nums; }

  .moto-chip { display:inline-block; font-size:10px; font-weight:700; padding:1px 6px; border-radius:4px; letter-spacing:0.2px; white-space:nowrap; line-height:1.4; vertical-align:middle; }
  .mc-ducati     { background:rgba(226,0,26,0.18);  color:#ff5470; border:0.5px solid rgba(226,0,26,0.45); }
  .mc-yamaha     { background:rgba(0,53,160,0.22);  color:#5b9eff; border:0.5px solid rgba(0,120,255,0.5); }
  .mc-triumph    { background:rgba(154,156,158,0.18); color:#d0d3d6; border:0.5px solid rgba(200,16,46,0.45); }
  .mc-kawasaki   { background:rgba(105,190,40,0.18); color:#8de04a; border:0.5px solid rgba(105,190,40,0.45); }
  .mc-honda      { background:rgba(204,0,0,0.18);   color:#ff6b6b; border:0.5px solid rgba(204,0,0,0.45); }
  .mc-qj         { background:rgba(0,150,136,0.20); color:#4fd1c5; border:0.5px solid rgba(0,200,180,0.45); }
  .mc-zxmoto     { background:rgba(255,107,0,0.20); color:#ff9248; border:0.5px solid rgba(255,107,0,0.5); }
  .mc-mvagusta   { background:rgba(201,48,166,0.20); color:#e074d8; border:0.5px solid rgba(220,70,200,0.5); }
  .mc-default    { background:rgba(142,142,147,0.16); color:var(--sec2); border:0.5px solid var(--sep); }
  .moto-dot { display:inline-block; width:6px; height:6px; border-radius:50%; margin-right:4px; vertical-align:middle; }
  .moto-dot.mc-ducati { background:#ff5470; } .moto-dot.mc-yamaha { background:#5b9eff; }
  .moto-dot.mc-triumph { background:#d0d3d6; } .moto-dot.mc-kawasaki { background:#8de04a; }
  .moto-dot.mc-honda { background:#ff6b6b; } .moto-dot.mc-qj { background:#4fd1c5; }
  .moto-dot.mc-zxmoto { background:#ff9248; } .moto-dot.mc-mvagusta { background:#e074d8; }
  .moto-dot.mc-default { background:var(--sec2); }

  @keyframes pulse-ring {
    0% { transform: scale(0.95); box-shadow: 0 0 0 0 rgba(255,159,10,0.65); }
    70% { transform: scale(1); box-shadow: 0 0 0 6px rgba(255,159,10,0); }
    100% { transform: scale(0.95); box-shadow: 0 0 0 0 rgba(255,159,10,0); }
  }
  @keyframes hb-pulse { 0%, 100% { opacity: 1; } 50% { opacity: 0.35; } }
  @keyframes bp-fade-up {
    from { opacity: 0; transform: translateY(12px) scale(0.99); }
    to { opacity: 1; transform: translateY(0) scale(1); }
  }
  @keyframes svg-draw {
    from { stroke-dashoffset: 100; }
    to { stroke-dashoffset: 0; }
  }
  @keyframes bp-scan {
    0% { transform: translateX(-120%); }
    100% { transform: translateX(220%); }
  }
  @keyframes light-blink {
    0%, 100% { opacity: 0.35; transform: scale(0.9); }
    50% { opacity: 1; transform: scale(1.1); }
  }
  .anim-in { animation: bp-fade-up 0.42s cubic-bezier(0.22, 1, 0.36, 1) both; animation-delay: calc(var(--stagger, 0) * 30ms); }
  .svg-line { stroke-dasharray: 100; stroke-dashoffset: 100; animation: svg-draw 1s cubic-bezier(0.22, 1, 0.36, 1) forwards; }
  .start-lights { display:inline-flex; align-items:center; gap:4px; padding:3px 7px; border-radius:999px; background:rgba(0,0,0,0.35); border:1px solid var(--sep); }
  .start-lights i { width:6px; height:6px; border-radius:50%; background:var(--danger); display:inline-block; animation: light-blink 1.6s infinite; }
  .start-lights i:nth-child(2) { animation-delay: .15s; }
  .start-lights i:nth-child(3) { animation-delay: .3s; }
  .start-lights i:nth-child(4) { animation-delay: .45s; }
  .start-lights i:nth-child(5) { animation-delay: .6s; background:var(--ssp-bright); }
  .spot-card { position:relative; overflow:hidden; }
  .spot-card::before {
    content:''; position:absolute; inset:0; pointer-events:none; opacity:0; transition:opacity .25s;
    background:radial-gradient(280px circle at var(--mx, 50%) var(--my, 50%), rgba(255,159,10,0.12), transparent 68%);
  }
  .spot-card:hover::before { opacity:1; }
  .bp-corners { position:relative; }
  .bp-corners::after {
    content:''; position:absolute; top:0; left:0; width:45%; height:1px; pointer-events:none;
    background:linear-gradient(90deg, transparent, rgba(255,159,10,0.65), transparent);
    animation: bp-scan 4.5s ease-in-out infinite;
  }
  @media (prefers-reduced-motion: reduce) {
    *, *::before, *::after { animation-duration: 0.01ms !important; transition-duration: 0.01ms !important; }
  }
  .status-pill { display:inline-flex; align-items:center; gap:5px; font-size:10px; font-weight:700; padding:3px 8px; border-radius:999px; letter-spacing:0.4px; text-transform:uppercase; white-space:nowrap; border:1px solid transparent; }
  .status-pill .dot { width:6px; height:6px; border-radius:50%; flex-shrink:0; }
  .status-pill.finished { background:rgba(48,209,88,0.12); color:var(--ssp-bright); border-color:rgba(48,209,88,0.28); }
  .status-pill.finished .dot { background:var(--ssp-bright); }
  .status-pill.live { background:rgba(255,159,10,0.14); color:var(--accent); border-color:rgba(255,159,10,0.35); }
  .status-pill.live .dot { background:var(--accent); animation: pulse-ring 1.8s infinite; }
  .status-pill.upcoming { background:rgba(152,152,159,0.1); color:var(--sec); border-color:rgba(255,255,255,0.1); }
  .status-pill.upcoming .dot { background:var(--sec2); }

  .app { display:grid; grid-template-columns:300px 1fr; height:100vh; width:100vw; }
  .mobile-bar { display:none; }
  .sb-backdrop { display:none; }

  .sidebar { background:var(--bg-soft); border-right:1px solid var(--sep); display:flex; flex-direction:column; overflow:hidden; }
  .sb-header { padding:16px 20px 12px; border-bottom:1px solid var(--sep); }
  .brand { display:flex; align-items:center; justify-content:space-between; gap:8px; margin-bottom:6px; }
  .ssp-badge { background:linear-gradient(135deg,#0a8a0a,#006600); color:#fff; font-size:10px; font-weight:700; padding:3px 7px; border-radius:5px; letter-spacing:0.5px; }
  .season-pills { display:flex; gap:4px; }
  .season-pill { background:var(--card); color:var(--sec); border:1px solid var(--sep); border-radius:6px; font-size:11px; font-weight:700; padding:2px 8px; cursor:pointer; transition:all .15s; }
  .season-pill:hover { color:var(--label); border-color:var(--sep-strong); }
  .season-pill.active { background:rgba(255,159,10,0.16); color:var(--accent); border-color:rgba(255,159,10,0.45); }
  .sb-header h1 { font-size:16px; font-weight:700; letter-spacing:-0.3px; }
  .sb-header .sub { font-size:11px; color:var(--sec); margin-top:3px; }
  .cmdk-btn {
    margin-top:10px; width:100%; display:flex; align-items:center; justify-content:space-between;
    background:var(--card); color:var(--sec); border:1px solid var(--sep); border-radius:8px;
    padding:6px 10px; font-size:11px; cursor:pointer; transition:border-color .15s;
  }
  .cmdk-btn:hover { border-color:var(--sep-strong); color:var(--label); }
  .kbd { font-size:10px; padding:1px 5px; border-radius:4px; background:var(--card-2); border:1px solid var(--sep); color:var(--sec2); }

  .sb-stats { display:grid; grid-template-columns:repeat(3,1fr); gap:6px; padding:10px 20px; border-bottom:1px solid var(--sep); }
  .sb-stat { text-align:center; }
  .sb-stat .v { font-size:18px; font-weight:700; color:var(--accent); }
  .sb-stat .l { font-size:9px; color:var(--sec); text-transform:uppercase; letter-spacing:0.3px; margin-top:1px; }

  .sb-nav { flex:1; overflow-y:auto; padding:10px 12px; }
  .sb-nav::-webkit-scrollbar { width:6px; }
  .sb-nav::-webkit-scrollbar-thumb { background:var(--sep); border-radius:3px; }
  .nav-label { font-size:10px; font-weight:700; color:var(--sec2); text-transform:uppercase; letter-spacing:1px; padding:10px 8px 6px; }
  .nav-item { display:flex; align-items:center; gap:10px; padding:8px 10px; border-radius:8px; cursor:pointer; color:var(--sec); font-size:13px; font-weight:500; transition:all .15s; border:1px solid transparent; }
  .nav-item:hover { background:var(--card); color:var(--label); }
  .nav-item.active { background:var(--card-2); color:var(--label); border-color:var(--sep); box-shadow:var(--bp-highlight); }
  .nav-item .ico { width:18px; text-align:center; font-size:14px; }
  .nav-item.active .ico { color:var(--accent); }
  .nav-divider { height:1px; background:var(--sep); margin:8px 8px; }
  .round-item { display:flex; align-items:center; gap:8px; padding:7px 10px; border-radius:8px; cursor:pointer; color:var(--sec); font-size:12px; transition:all .15s; }
  .round-item:hover { background:var(--card); color:var(--label); }
  .round-item.active { background:rgba(0,122,31,0.22); color:var(--ssp-bright); }
  .round-item .nm { flex:1; overflow:hidden; text-overflow:ellipsis; white-space:nowrap; }
  .round-item .dt { font-size:9px; color:var(--sec2); }
  .status-dot { display:inline-block; width:7px; height:7px; border-radius:50%; flex-shrink:0; }
  .status-dot.finished { background:var(--ssp-bright); box-shadow:0 0 4px rgba(48,209,88,0.45); }
  .status-dot.live { background:var(--accent); animation: pulse-ring 1.8s infinite; }
  .status-dot.upcoming { background:var(--sec2); }

  .sb-footer { padding:10px 16px; border-top:1px solid var(--sep); font-size:10px; color:var(--sec2); }
  .job-heartbeat { display:flex; align-items:center; gap:7px; padding:6px 10px; background:var(--card); border:1px solid var(--sep); border-radius:8px; color:var(--sec); font-size:10px; }
  .job-heartbeat .hb-dot { width:6px; height:6px; border-radius:50%; background:var(--ssp-bright); animation: hb-pulse 2.4s infinite; flex-shrink:0; }
  .job-heartbeat .hb-meta { margin-left:auto; color:var(--sec2); }

  .main { overflow-y:auto; position:relative; background-image: radial-gradient(rgba(255,255,255,0.045) 1px, transparent 1px); background-size: 22px 22px; }
  .main::-webkit-scrollbar { width:8px; }
  .main::-webkit-scrollbar-thumb { background:var(--sep); border-radius:4px; }
  .main-inner { padding:24px 28px 56px; max-width:1500px; }

  .page-title { display:flex; align-items:center; flex-wrap:wrap; gap:10px; margin-bottom:4px; }
  .page-title h2 { font-size:24px; font-weight:700; letter-spacing:-0.5px; }
  .page-title .cnt { font-size:12px; color:var(--sec); background:var(--card); border:1px solid var(--sep); padding:2px 9px; border-radius:999px; }
  .page-desc { font-size:12px; color:var(--sec); margin-bottom:18px; }

  /* 通用分段切换 */
  .seg-bar { display:inline-flex; gap:4px; padding:3px; background:var(--card); border:1px solid var(--sep); border-radius:10px; }
  .seg-btn { background:transparent; color:var(--sec); border:none; border-radius:7px; padding:5px 12px; font-size:12px; font-weight:600; cursor:pointer; transition:all .15s; }
  .seg-btn:hover { color:var(--label); }
  .seg-btn.active { background:var(--card-2); color:var(--label); box-shadow:var(--bp-highlight); }

  .season-cards { display:grid; grid-template-columns:repeat(auto-fit, minmax(300px, 1fr)); gap:12px; margin-bottom:18px; }
  .season-card { background:linear-gradient(180deg, rgba(30,32,38,0.92), rgba(21,22,26,0.96)); border:1px solid var(--sep); border-radius:14px; padding:15px 18px; box-shadow:var(--bp-highlight); cursor:pointer; transition:all .18s ease; }
  .season-card:hover { border-color:var(--sep-strong); transform:translateY(-1px); }
  .season-card.active { border-color:rgba(255,159,10,0.55); box-shadow:0 0 0 1px rgba(255,159,10,0.18), var(--bp-highlight); }
  .sc-top { display:flex; align-items:center; justify-content:space-between; gap:8px; margin-bottom:10px; }
  .sc-year { font-size:20px; font-weight:800; letter-spacing:-0.5px; display:flex; align-items:center; gap:8px; }
  .sc-year .tag { font-size:10px; font-weight:700; padding:2px 6px; border-radius:4px; background:var(--card-2); color:var(--sec); border:1px solid var(--sep); }
  .sc-metrics { display:flex; gap:14px; font-size:11px; color:var(--sec); margin-bottom:10px; }
  .sc-metrics b { color:var(--label); font-weight:700; }
  .sc-foot { padding-top:10px; border-top:1px dashed var(--sep); display:flex; align-items:center; justify-content:space-between; gap:8px; font-size:12px; }
  .sc-champ { display:flex; align-items:center; gap:6px; min-width:0; }
  .sc-champ .nm { font-weight:700; white-space:nowrap; overflow:hidden; text-overflow:ellipsis; }

  .timeline-card { background:var(--card); border:1px solid var(--sep); border-radius:14px; padding:14px 18px; margin-bottom:18px; box-shadow:var(--bp-highlight); }
  .tl-head { display:flex; align-items:center; justify-content:space-between; flex-wrap:wrap; gap:8px; margin-bottom:12px; }
  .tl-head h3 { font-size:13px; font-weight:600; display:flex; align-items:center; gap:8px; }
  .tl-progress-bar { height:4px; background:var(--card-2); border-radius:999px; overflow:hidden; margin-bottom:12px; }
  .tl-progress-fill { height:100%; background:linear-gradient(90deg, var(--ssp-bright), var(--accent)); border-radius:999px; transition:width .4s ease; }
  .tl-steps { display:grid; grid-template-columns:repeat(auto-fit, minmax(76px, 1fr)); gap:6px; }
  .tl-step { background:var(--card-2); border:1px solid var(--sep); border-radius:8px; padding:7px 6px; text-align:center; cursor:pointer; transition:all .15s; }
  .tl-step:hover { border-color:var(--sep-strong); transform:translateY(-1px); }
  .tl-step.finished { border-color:rgba(48,209,88,0.28); background:rgba(48,209,88,0.06); }
  .tl-step.next { border-color:rgba(255,159,10,0.45); background:rgba(255,159,10,0.08); }
  .tl-step .st-code { font-size:11px; font-weight:700; margin-top:2px; }
  .tl-step .st-dt { font-size:9px; color:var(--sec2); margin-top:1px; }

  .hero-grid { display:grid; grid-template-columns:repeat(4,1fr); gap:12px; margin-bottom:18px; }
  .hero-card { background:var(--card); border-radius:14px; padding:16px 18px; border:1px solid var(--sep); box-shadow:var(--bp-highlight); }
  .hero-card.lead { background:linear-gradient(135deg,#181920,#22242c); grid-column:span 2; display:flex; align-items:center; gap:14px; }
  .hero-card .crown { font-size:30px; }
  .hero-card .ti { font-size:10px; font-weight:700; letter-spacing:1px; text-transform:uppercase; }
  .hero-card .ti.gold { color:var(--gold); } .hero-card .ti.blue { color:var(--blue); } .hero-card .ti.green { color:var(--ssp-bright); }
  .hero-card .nm { font-size:17px; font-weight:700; margin-top:3px; }
  .hero-card .mt { font-size:11px; color:var(--sec); margin-top:2px; }

  .card { background:var(--card); border-radius:14px; overflow:hidden; border:1px solid var(--sep); box-shadow:var(--bp-highlight); margin-bottom:16px; }
  .card-hd { padding:13px 18px; display:flex; align-items:center; justify-content:space-between; flex-wrap:wrap; gap:8px; border-bottom:1px solid var(--sep); }
  .card-hd h3 { font-size:14px; font-weight:600; }
  .card-hd .meta { font-size:11px; color:var(--sec); }

  .round-cards-grid { display:grid; grid-template-columns:repeat(auto-fill, minmax(290px, 1fr)); gap:12px; }
  .round-card { background:var(--card); border:1px solid var(--sep); border-radius:12px; padding:13px 15px; box-shadow:var(--bp-highlight); cursor:pointer; transition:all .16s ease; display:flex; flex-direction:column; gap:10px; }
  .round-card:hover { border-color:var(--sep-strong); background:var(--card-2); transform:translateY(-1px); }
  .rc-top { display:flex; align-items:flex-start; justify-content:space-between; gap:8px; }
  .rc-title { font-size:13px; font-weight:700; line-height:1.3; }
  .rc-sub { font-size:11px; color:var(--sec); margin-top:2px; }
  .rc-races { display:grid; grid-template-columns:1fr 1fr; gap:8px; padding-top:8px; border-top:1px dashed var(--sep); }
  .rc-race-box { background:rgba(0,0,0,0.22); border:1px solid var(--sep); border-radius:8px; padding:7px 9px; min-width:0; }
  .rc-race-box .lbl { font-size:9px; font-weight:700; color:var(--sec2); text-transform:uppercase; }
  .rc-race-box .win { font-size:11px; font-weight:600; margin-top:2px; white-space:nowrap; overflow:hidden; text-overflow:ellipsis; }
  .rc-race-box .fl { font-size:10px; color:var(--accent); margin-top:2px; }
  .rc-upcoming-note { padding-top:8px; border-top:1px dashed var(--sep); font-size:11px; color:var(--sec); display:flex; align-items:center; justify-content:space-between; }

  .cols-2 { display:grid; grid-template-columns:1fr 1fr; gap:16px; }
  .filter-bar { display:flex; align-items:center; flex-wrap:wrap; gap:8px; margin-bottom:14px; }
  .search-input { background:var(--card); color:var(--label); border:1px solid var(--sep); border-radius:8px; padding:7px 12px; font-size:12px; min-width:210px; outline:none; }
  .search-input:focus { border-color:var(--accent); }
  .filter-chips { display:flex; align-items:center; flex-wrap:wrap; gap:6px; }
  .f-chip { background:var(--card); color:var(--sec); border:1px solid var(--sep); border-radius:999px; font-size:11px; font-weight:600; padding:4px 10px; cursor:pointer; transition:all .15s; }
  .f-chip:hover { color:var(--label); border-color:var(--sep-strong); }
  .f-chip.active { background:rgba(255,159,10,0.16); color:var(--accent); border-color:rgba(255,159,10,0.45); }

  .tbl-wrap { overflow-x:auto; }
  .tbl-row { display:grid; align-items:center; gap:6px; padding:8px 18px; border-bottom:1px solid var(--sep); transition:background .12s; cursor:pointer; }
  .tbl-row:last-child { border-bottom:none; }
  .tbl-row:hover { background:var(--card-2); }
  .tbl-row.head { cursor:default; font-size:10px; font-weight:600; color:var(--sec2); text-transform:uppercase; letter-spacing:0.5px; padding:7px 18px; background:var(--card-2); }
  .tbl-row.head:hover { background:var(--card-2); }
  .sort-th { cursor:pointer; user-select:none; }
  .sort-th:hover { color:var(--label); }
  .sort-th.active { color:var(--accent); }

  .sb-row { grid-template-columns:34px 36px 1fr 56px 56px 58px; }
  .pos { font-weight:700; text-align:center; color:var(--sec); font-size:14px; }
  .pos.p1 { color:var(--gold); } .pos.p2 { color:var(--silver); } .pos.p3 { color:var(--bronze); }
  .num-badge { background:var(--card-2); color:#fff; font-size:11px; font-weight:700; height:22px; border-radius:5px; display:flex; align-items:center; justify-content:center; border:1px solid var(--sep); }
  .rdr-name { font-size:13px; font-weight:500; overflow:hidden; text-overflow:ellipsis; white-space:nowrap; }
  .rdr-name .fl { margin-right:3px; }
  .rdr-sub { font-size:10px; color:var(--sec); margin-top:1px; }
  .rdr-sub .w { color:var(--accent); font-weight:600; }
  .col-num { text-align:right; font-size:13px; }
  .col-num.accent { color:var(--accent); font-weight:700; }
  .col-num.muted { color:var(--sec); font-size:12px; }

  .race-row { grid-template-columns:36px 34px 145px 1fr 48px 50px 38px 78px 66px 66px 72px; min-width:790px; }
  .tm-col { min-width:0; overflow:hidden; }
  .tm-cell { display:flex; flex-direction:column; gap:2px; }
  .tm-team { font-size:11px; color:var(--sec2); overflow:hidden; text-overflow:ellipsis; white-space:nowrap; }
  .tm-moto { line-height:1.5; }
  .gain-pos { color:var(--ssp-bright); font-weight:700; font-size:11px; text-align:center; }
  .gain-neg { color:var(--danger); font-weight:700; font-size:11px; text-align:center; }
  .gain-zero { color:var(--sec2); font-size:11px; text-align:center; }

  .mfr-list { display:flex; flex-direction:column; gap:8px; padding:8px 18px 14px; }
  .mfr-row { display:grid; grid-template-columns:32px 1fr 70px; align-items:center; gap:12px; padding:8px 4px; border-bottom:1px solid var(--sep); }
  .mfr-row:last-child { border-bottom:none; }
  .mfr-rank { text-align:center; font-weight:700; font-size:14px; color:var(--sec2); width:26px; height:26px; line-height:26px; border-radius:6px; background:rgba(142,142,147,0.12); }
  .mfr-rank.p1 { background:rgba(255,204,0,0.18); color:#ffd60a; }
  .mfr-rank.p2 { background:rgba(142,142,147,0.22); color:#d1d1d6; }
  .mfr-rank.p3 { background:rgba(199,135,75,0.22); color:#e0a875; }
  .mfr-info { min-width:0; }
  .mfr-name { display:flex; align-items:center; gap:8px; margin-bottom:5px; }
  .mfr-cn { font-size:11px; color:var(--sec2); }
  .mfr-bar-bg { height:8px; background:rgba(58,58,60,0.6); border-radius:4px; overflow:hidden; }
  .mfr-bar { height:100%; border-radius:4px; transition:width 0.6s ease; }
  .mfr-bar.mc-ducati { background:#ff5470; } .mfr-bar.mc-yamaha { background:#5b9eff; }
  .mfr-bar.mc-triumph { background:#d0d3d6; } .mfr-bar.mc-kawasaki { background:#8de04a; }
  .mfr-bar.mc-honda { background:#ff6b6b; } .mfr-bar.mc-qj { background:#4fd1c5; }
  .mfr-bar.mc-zxmoto { background:#ff9248; } .mfr-bar.mc-mvagusta { background:#e074d8; }
  .mfr-bar.mc-default { background:var(--sec2); }
  .mfr-pts { text-align:right; font-weight:700; font-size:18px; color:var(--accent); }

  /* 积分走势 SVG */
  .svg-chart-wrap { padding:14px 18px; overflow-x:auto; }
  .svg-legend { display:flex; flex-wrap:wrap; gap:12px; margin-top:10px; font-size:11px; color:var(--sec); }
  .svg-legend span { display:inline-flex; align-items:center; gap:5px; }
  .svg-legend i { width:10px; height:3px; border-radius:2px; display:inline-block; }

  /* PK 对比栏 */
  .pk-box { background:var(--card); border:1px solid var(--sep); border-radius:14px; padding:16px 18px; margin-bottom:16px; box-shadow:var(--bp-highlight); }
  .pk-controls { display:flex; align-items:center; flex-wrap:wrap; gap:10px; margin-bottom:14px; }
  .pk-select { background:var(--card-2); color:var(--label); border:1px solid var(--sep); border-radius:8px; padding:6px 10px; font-size:12px; min-width:190px; }
  .pk-grid { display:grid; grid-template-columns:1fr 90px 1fr; gap:8px; align-items:center; }
  .pk-val-l { text-align:right; font-weight:700; font-size:14px; }
  .pk-val-r { text-align:left; font-weight:700; font-size:14px; }
  .pk-lbl { text-align:center; font-size:10px; color:var(--sec2); text-transform:uppercase; }
  .pk-win { color:var(--accent); }

  /* 规则专页 */
  .rules-grid { display:grid; grid-template-columns:repeat(auto-fit, minmax(280px, 1fr)); gap:12px; margin-bottom:16px; }
  .rule-card { background:var(--card); border:1px solid var(--sep); border-radius:14px; padding:16px 18px; box-shadow:var(--bp-highlight); }
  .rule-card .r-tag { display:inline-block; font-size:10px; font-weight:700; padding:2px 8px; border-radius:999px; background:rgba(255,159,10,0.14); color:var(--accent); border:1px solid rgba(255,159,10,0.3); margin-bottom:8px; }
  .rule-card h4 { font-size:14px; font-weight:700; margin-bottom:6px; }
  .rule-card p { font-size:12px; color:var(--sec); line-height:1.55; }
  .pts-scale-bar { display:grid; grid-template-columns:repeat(15, 1fr); gap:4px; padding:14px 18px; }
  .pts-cell { background:var(--card-2); border:1px solid var(--sep); border-radius:8px; padding:8px 4px; text-align:center; }
  .pts-cell .rk { font-size:9px; color:var(--sec2); }
  .pts-cell .pt { font-size:14px; font-weight:800; color:var(--accent); margin-top:2px; }

  .rd-date { font-size:12px; color:var(--sec); margin-bottom:14px; }
  .rd-grid { display:grid; grid-template-columns:repeat(3,1fr); gap:10px; margin-bottom:18px; }
  .rd-grid .card { padding:14px 16px; margin-bottom:0; }
  .rd-grid .card .big-label { font-size:9px; color:var(--sec2); text-transform:uppercase; letter-spacing:0.5px; margin-bottom:4px; }
  .rd-grid .card .big-val { font-size:16px; font-weight:700; }
  .rd-grid .card .big-sub { font-size:11px; color:var(--sec); margin-top:2px; }

  .hist-row { display:grid; grid-template-columns:54px 1fr 1fr; align-items:center; gap:8px; padding:8px 14px; border-bottom:1px solid var(--sep); font-size:12px; }
  .hist-row:last-child { border-bottom:none; }
  .hist-row.head { font-size:10px; color:var(--sec2); text-transform:uppercase; background:var(--card-2); padding:6px 14px; }
  .hist-year { font-weight:700; color:var(--sec); }
  .hist-race { color:var(--label); font-weight:600; }
  .hist-fl { font-size:11px; color:var(--sec2); }

  .race-meta-bar { background:var(--card); border-radius:14px; padding:14px 18px; margin-bottom:14px; border:1px solid var(--sep); box-shadow:var(--bp-highlight); display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:14px; }
  .race-tab-btn { padding:7px 16px; background:var(--card-2); color:var(--sec); border:1px solid var(--sep); border-radius:8px; font-size:12px; font-weight:600; cursor:pointer; transition:all .15s; }
  .race-tab-btn.active { background:var(--ssp); color:#fff; border-color:rgba(52,199,89,0.45); }
  .expand-btn { width:100%; padding:9px 14px; background:var(--card-2); color:var(--sec); border:none; border-top:1px solid var(--sep); font-size:11px; font-weight:600; cursor:pointer; }
  .expand-btn:hover { color:var(--accent); }
  .fl-badge { display:inline-flex; align-items:center; gap:4px; background:rgba(255,159,10,0.15); color:var(--accent); padding:3px 8px; border-radius:6px; font-size:11px; font-weight:600; }
  .gap-cell { text-align:right; font-size:11px; color:var(--sec); }
  .fl-cell { text-align:right; font-size:11px; color:var(--sec); }
  .fl-cell.best { color:var(--accent); font-weight:700; }

  /* 热力图吸顶与联动 */
  .heatmap-card { background:var(--card); border-radius:14px; border:1px solid var(--sep); overflow:hidden; box-shadow:var(--bp-highlight); }
  .heatmap-wrap { padding:8px 18px 18px; overflow-x:auto; }
  .heatmap { display:grid; gap:3px; font-size:11px; min-width:820px; }
  .hm-head { display:grid; gap:3px; grid-template-columns:175px repeat(var(--ncol), minmax(0,1fr)); margin-bottom:6px; }
  .hm-hd-grp { text-align:center; font-size:10px; color:var(--sec); font-weight:600; padding:4px 0; border-bottom:1px solid var(--sep); }
  .hm-body-row { display:grid; gap:3px; grid-template-columns:175px repeat(var(--ncol), minmax(0,1fr)); align-items:center; }
  .hm-body-row:hover .hm-lbl { color:var(--accent); }
  .hm-lbl { position:sticky; left:0; z-index:2; background:var(--card); font-size:11px; color:var(--label); padding:5px 8px; white-space:nowrap; overflow:hidden; text-overflow:ellipsis; cursor:pointer; border-right:1px solid var(--sep); }
  .hm-cell { text-align:center; padding:5px 0; border-radius:4px; font-weight:700; font-size:11px; color:#fff; cursor:pointer; transition:transform .1s, opacity .15s; }
  .hm-cell:hover { transform:scale(1.15); }
  .hm-cell.dim { opacity:0.18; }
  .hm-cell.p1 { background:var(--gold); color:#000; }
  .hm-cell.p2 { background:var(--silver); color:#000; }
  .hm-cell.p3 { background:var(--bronze); }
  .hm-cell.p4t6 { background:#0a8a0a; }
  .hm-cell.p7t10 { background:#3a6b3a; }
  .hm-cell.p11p { background:#2c2c2e; color:var(--sec); }
  .hm-cell.dnf { background:#5c1f1c; color:var(--danger); }
  .hm-cell.empty { background:#111113; color:var(--sec2); }
  .legend { display:flex; gap:10px; flex-wrap:wrap; padding:10px 18px; font-size:11px; color:var(--sec); border-top:1px solid var(--sep); }
  .legend-btn { display:inline-flex; align-items:center; gap:5px; padding:3px 8px; border-radius:6px; border:1px solid transparent; cursor:pointer; background:transparent; color:var(--sec); font-size:11px; }
  .legend-btn:hover { background:var(--card-2); color:var(--label); }
  .legend-btn.active { border-color:var(--accent); color:var(--accent); background:rgba(255,159,10,0.1); }
  .legend-btn i { width:10px; height:10px; border-radius:2px; display:inline-block; }

  /* 车手抽屉 & Cmd+K 面板 */
  .drawer { position:fixed; inset:0; z-index:100; visibility:hidden; opacity:0; transition:opacity .25s; }
  .drawer.open { visibility:visible; opacity:1; }
  .drawer-mask { position:absolute; inset:0; background:rgba(0,0,0,0.62); backdrop-filter:blur(4px); }
  .drawer-panel { position:absolute; right:0; top:0; bottom:0; width:min(580px, 94vw); background:var(--card); border-left:1px solid var(--sep); overflow-y:auto; transform:translateX(100%); transition:transform .3s cubic-bezier(0.2,0.8,0.2,1); }
  .drawer.open .drawer-panel { transform:translateX(0); }
  .dr-close { position:absolute; top:14px; right:18px; background:var(--card-2); color:var(--sec); border:1px solid var(--sep); width:30px; height:30px; border-radius:50%; font-size:16px; cursor:pointer; z-index:2; }
  .dr-header { padding:24px 28px 18px; border-bottom:1px solid var(--sep); background:linear-gradient(135deg,#181920,#22242c); }
  .dr-header .nb { font-size:12px; color:var(--accent); font-weight:700; }
  .dr-header .nm { font-size:24px; font-weight:800; margin-top:2px; }
  .dr-header .ct { font-size:13px; color:var(--sec); margin-top:4px; }
  .dr-stats { display:grid; grid-template-columns:repeat(4,1fr); gap:1px; background:var(--sep); margin:18px 28px; border-radius:12px; overflow:hidden; border:1px solid var(--sep); }
  .dr-stat { background:var(--card-2); padding:12px 4px; text-align:center; }
  .dr-stat .v { font-size:18px; font-weight:800; }
  .dr-stat .v.gold { color:var(--gold); } .dr-stat .v.accent { color:var(--accent); }
  .dr-stat .l { font-size:10px; color:var(--sec); margin-top:2px; }
  .dr-section-t { font-size:11px; font-weight:700; color:var(--sec); margin:18px 28px 10px; text-transform:uppercase; letter-spacing:0.8px; }
  .pr-grid { display:grid; grid-template-columns:1fr 1fr; gap:8px; padding:0 28px 28px; }
  .pr-row { display:grid; grid-template-columns:1fr 40px 1fr; align-items:center; gap:6px; padding:9px 12px; background:var(--card-2); border:1px solid var(--sep); border-radius:10px; }
  .pr-row .rnd { font-size:12px; font-weight:500; }
  .pr-row .rc { font-size:9px; color:var(--sec2); }
  .pr-row .pp { text-align:center; font-weight:800; font-size:14px; }
  .pr-row .pp.p1 { color:var(--gold); } .pr-row .pp.p2 { color:var(--silver); } .pr-row .pp.p3 { color:var(--bronze); } .pr-row .pp.dnf { color:var(--danger); font-size:10px; }
  .pr-row .ft { text-align:right; font-size:10px; color:var(--sec); }
  .pr-row .ft.best { color:var(--accent); font-weight:700; }

  .cmdk-modal { position:fixed; inset:0; z-index:120; display:none; align-items:flex-start; justify-content:center; padding-top:12vh; background:rgba(0,0,0,0.68); backdrop-filter:blur(4px); }
  .cmdk-modal.open { display:flex; }
  .cmdk-box { width:min(540px, 92vw); background:var(--card); border:1px solid var(--sep-strong); border-radius:14px; overflow:hidden; box-shadow:0 20px 60px rgba(0,0,0,0.6); }
  .cmdk-inp { width:100%; background:var(--card-2); color:var(--label); border:none; border-bottom:1px solid var(--sep); padding:14px 16px; font-size:14px; outline:none; }
  .cmdk-list { max-height:360px; overflow-y:auto; }
  .cmdk-item { display:flex; align-items:center; justify-content:space-between; padding:10px 16px; border-bottom:1px solid var(--sep); cursor:pointer; font-size:13px; }
  .cmdk-item:hover { background:var(--card-2); }
  .cmdk-item .ty { font-size:10px; color:var(--sec2); background:var(--card-2); border:1px solid var(--sep); padding:1px 6px; border-radius:4px; }

  .back-top { position:fixed; right:20px; bottom:20px; z-index:45; background:var(--card-2); color:var(--label); border:1px solid var(--sep-strong); border-radius:999px; padding:8px 12px; font-size:12px; cursor:pointer; display:none; box-shadow:0 6px 20px rgba(0,0,0,0.45); }
  .back-top.show { display:block; }

  .empty-note { color:var(--sec); font-size:13px; padding:36px 20px; text-align:center; background:var(--card); border:1px solid var(--sep); border-radius:14px; }

  @media (max-width: 960px) {
    body { overflow:auto; }
    .app { grid-template-columns:1fr; height:auto; min-height:100vh; width:100%; }
    .mobile-bar { display:flex; align-items:center; justify-content:space-between; gap:10px; position:sticky; top:0; z-index:40; padding:10px 16px; background:rgba(11,12,16,0.92); backdrop-filter:blur(10px); border-bottom:1px solid var(--sep); }
    .mobile-menu-btn { background:var(--card-2); color:var(--label); border:1px solid var(--sep); border-radius:8px; padding:6px 10px; font-size:13px; cursor:pointer; }
    .sidebar { position:fixed; left:0; top:0; bottom:0; width:280px; z-index:60; transform:translateX(-100%); transition:transform .25s ease; }
    .sidebar.open { transform:translateX(0); }
    .sb-backdrop.open { display:block; position:fixed; inset:0; z-index:55; background:rgba(0,0,0,0.6); }
    .main { overflow-y:visible; }
    .main-inner { padding:16px 14px 36px; }
    .hero-grid, .cols-2, .rd-grid, .pr-grid, .pk-grid { grid-template-columns:1fr; }
    .hero-card.lead { grid-column:span 1; }
    .pts-scale-bar { grid-template-columns:repeat(5, 1fr); }
    .sb-row { grid-template-columns:28px 32px 1fr 44px 46px 48px; padding:8px 12px; }
    .hist-row { grid-template-columns:46px 1fr; }
    .hist-row > div:nth-child(3) { grid-column:2; }
  }
</style>
</head>
<body>
<div class="mobile-bar">
  <button class="mobile-menu-btn" onclick="toggleSidebar()">☰ 菜单</button>
  <button class="mobile-menu-btn" onclick="openCmdK()">⌘K</button>
  <div class="season-pills" id="mobileSeasonPills"></div>
</div>
<div class="sb-backdrop" id="sbBackdrop" onclick="toggleSidebar(false)"></div>
<div class="app">
  <aside class="sidebar" id="sidebar">
    <div class="sb-header">
      <div class="brand">
        <span class="ssp-badge">WORLDSUPERSPORT</span>
        <div class="season-pills" id="seasonPills"></div>
      </div>
      <h1 id="sbTitle">__SEASON__ 成绩统计</h1>
      <div class="sub" id="subInfo"></div>
      <button class="cmdk-btn" onclick="openCmdK()"><span>🔍 搜索车手 / 分站 / 规则</span><span class="kbd">⌘K</span></button>
    </div>
    <div class="sb-stats">
      <div class="sb-stat"><div class="v" id="svRounds">0</div><div class="l">分站</div></div>
      <div class="sb-stat"><div class="v" id="svRaces">0</div><div class="l">场次</div></div>
      <div class="sb-stat"><div class="v" id="svRiders">0</div><div class="l">车手</div></div>
    </div>
    <nav class="sb-nav" id="sbNav">
      <div class="nav-label">视图</div>
      <div class="nav-item active" data-view="overview"><span class="ico">◉</span>赛季概览 & 赛历卡片</div>
      <div class="nav-item" data-view="standings"><span class="ico">🏆</span>积分榜 & 车手 PK</div>
      <div class="nav-item" data-view="teams"><span class="ico">🛡️</span>车队专栏</div>
      <div class="nav-item" data-view="manufacturers"><span class="ico">🏭</span>厂商专栏</div>
      <div class="nav-item" data-view="races"><span class="ico">🏁</span>比赛成绩</div>
      <div class="nav-item" data-view="heatmap"><span class="ico">▤</span>赛季全景</div>
      <div class="nav-item" data-view="analytics"><span class="ico">📊</span>深度分析与榜单</div>
      <div class="nav-item" data-view="rules"><span class="ico">📜</span>官方规则与解读</div>
      <div class="nav-divider"></div>
      <div class="nav-label" id="roundsNavLabel">分站赛程</div>
      <div id="roundList"></div>
    </nav>
    <div class="sb-footer" id="sbFooter"></div>
  </aside>

  <main class="main" id="mainScroll">
    <div class="main-inner" id="content"></div>
  </main>
</div>

<button class="back-top" id="backTop" onclick="scrollToTop()">↑ 顶部</button>

<div class="drawer" id="drawer">
  <div class="drawer-mask" onclick="closeDrawer()"></div>
  <div class="drawer-panel" id="drawerPanel"></div>
</div>

<div class="cmdk-modal" id="cmdkModal" onclick="if(event.target===this)closeCmdK()">
  <div class="cmdk-box">
    <input class="cmdk-inp" id="cmdkInput" type="text" placeholder="输入车手姓名、车号、分站代码或年份 (2026 / 2027)..." oninput="renderCmdKList(this.value)">
    <div class="cmdk-list" id="cmdkList"></div>
  </div>
</div>

<script>
const BUNDLE = __BUNDLE__;
const FLAGS = __FLAGS__;
const RACE_LABELS = {RC1:'Race 1', RC2:'Race 2'};
const CHART_COLORS = ['#ff9f0a','#5b9eff','#34c759','#ff5470','#e074d8'];
const CN_MFR = {
  'Yamaha':'雅马哈','Ducati':'杜卡迪','ZXMOTO':'张雪机车','Triumph':'凯旋',
  'Kawasaki':'川崎','Honda':'本田','MV Agusta':'奥古斯塔','QJ Motor':'钱江','QJMOTOR':'钱江'
};

let curSeason = BUNDLE.active_season || BUNDLE.season_order[0];
let curView = 'overview';
let curRound = '';
let curRaceTab = 'RC1';
let searchQuery = '';
let mfrFilter = 'ALL';
let roundCardFilter = 'ALL';
let roundLayout = 'cards';
let raceSort = { col:'pos', asc:true };
let hmHighlight = '';
let pkRiderA = '';
let pkRiderB = '';
let expandedRaces = {};

function D(){ return BUNDLE.seasons[curSeason] || BUNDLE.seasons[BUNDLE.season_order[0]]; }
function getRounds(d){ return d.round_order.map(k => ({k, ...d.rounds[k]})); }
function getRacesByRound(d){
  const map = {};
  d.races.forEach(r => { (map[r.round] = map[r.round] || []).push(r); });
  return map;
}

function fmtLap(ms){
  if(!ms) return '—';
  ms = Math.round(ms);
  const m = Math.floor(ms/60000), s = Math.floor((ms%60000)/1000), x = ms%1000;
  return m + ':' + String(s).padStart(2,'0') + '.' + String(x).padStart(3,'0');
}
function fmtGap(ms){
  if(ms == null || ms <= 0) return '—';
  const s = ms/1000;
  if(s < 60) return '+' + s.toFixed(3);
  const m = Math.floor(s/60);
  return '+' + m + ':' + (s%60).toFixed(1);
}
function fmtTime(ms){
  if(ms == null || ms <= 0) return '—';
  ms = Math.round(ms);
  const totSec = Math.floor(ms/1000), mm = Math.floor(totSec/60), ss = totSec%60, x = ms%1000;
  const hh = Math.floor(mm/60);
  const secStr = String(ss).padStart(2,'0') + '.' + String(x).padStart(3,'0');
  if(hh > 0) return hh + ':' + String(mm%60).padStart(2,'0') + ':' + secStr;
  return mm + ':' + secStr;
}
function flag(cc){ return FLAGS[cc] || '🏁'; }
function escH(s){
  return String(s == null ? '' : s)
    .replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;')
    .replace(/"/g,'&quot;').replace(/'/g,'&#39;');
}
function statusPill(status, customText){
  const cls = status==='FINISHED' ? 'finished' : (status==='LIVE'||status==='CURRENT') ? 'live' : 'upcoming';
  const txt = customText || (cls==='finished' ? '已完赛' : cls==='live' ? '进行中' : '未开始');
  return `<span class="status-pill ${cls}"><span class="dot"></span>${escH(txt)}</span>`;
}
function motCls(motorcycle){
  if(!motorcycle) return 'mc-default';
  const m = motorcycle.toLowerCase();
  if(m.includes('ducati')) return 'mc-ducati';
  if(m.includes('yamaha')) return 'mc-yamaha';
  if(m.includes('triumph')) return 'mc-triumph';
  if(m.includes('kawasaki')||m.includes('zx-6')||m.includes('ninja')) return 'mc-kawasaki';
  if(m.includes('honda')) return 'mc-honda';
  if(m.includes('qj motor')||m.includes('qjmoto')) return 'mc-qj';
  if(m.includes('zxmoto')) return 'mc-zxmoto';
  if(m.includes('mv agusta')) return 'mc-mvagusta';
  return 'mc-default';
}
function motBrand(motorcycle){
  if(!motorcycle) return '';
  const m = motorcycle.toLowerCase();
  if(m.includes('ducati')) return 'Ducati';
  if(m.includes('yamaha')) return 'Yamaha';
  if(m.includes('triumph')) return 'Triumph';
  if(m.includes('kawasaki')||m.includes('zx-6')||m.includes('ninja')) return 'Kawasaki';
  if(m.includes('honda')) return 'Honda';
  if(m.includes('qj motor')||m.includes('qjmoto')) return 'QJ Motor';
  if(m.includes('zxmoto')) return 'ZXMOTO';
  if(m.includes('mv agusta')) return 'MV Agusta';
  return motorcycle;
}
function motChip(motorcycle){ return motorcycle ? `<span class="moto-chip ${motCls(motorcycle)}">${escH(motorcycle)}</span>` : ''; }
function motDot(motorcycle){ return motorcycle ? `<span class="moto-dot ${motCls(motorcycle)}" title="${escH(motorcycle)}"></span>` : ''; }
function daysUntil(dateStr){
  if(!dateStr) return null;
  const target = new Date(dateStr + 'T00:00:00');
  const now = new Date();
  const today = new Date(now.getFullYear(), now.getMonth(), now.getDate());
  return Math.round((target - today) / 86400000);
}

function syncHash(){
  const parts = [curSeason, curView];
  if((curView==='races' || curView==='roundDetail') && curRound) parts.push(curRound);
  const nextHash = '#' + parts.join('/');
  if(location.hash !== nextHash) history.replaceState(null, '', nextHash);
}
function applyHash(){
  const raw = (location.hash || '').replace(/^#/, '');
  if(!raw) return;
  const parts = raw.split('/').filter(Boolean);
  if(parts[0] && BUNDLE.seasons[parts[0]]) curSeason = parts[0];
  const d = D();
  if(!curRound || !d.rounds[curRound]) curRound = d.round_order[0] || '';
  if(parts[1] && ['overview','standings','teams','manufacturers','races','roundDetail','heatmap','analytics','rules'].includes(parts[1])) curView = parts[1];
  if(parts[2] && d.rounds[parts[2]]) setRound(parts[2]);
}

function toggleSidebar(force){
  const sb = document.getElementById('sidebar');
  const bd = document.getElementById('sbBackdrop');
  const open = typeof force === 'boolean' ? force : !sb.classList.contains('open');
  sb.classList.toggle('open', open);
  bd.classList.toggle('open', open);
}
function scrollToTop(){
  const m = document.getElementById('mainScroll');
  if(m && m.scrollTop > 0) m.scrollTo({ top:0, behavior:'smooth' });
  else window.scrollTo({ top:0, behavior:'smooth' });
}

function selectSeason(yr){
  if(!BUNDLE.seasons[yr]) return;
  curSeason = yr;
  const d = D();
  curRound = d.round_order[0] || '';
  curRaceTab = 'RC1';
  searchQuery = '';
  mfrFilter = 'ALL';
  roundCardFilter = 'ALL';
  hmHighlight = '';
  pkRiderA = d.riders[0]?.id || '';
  pkRiderB = d.riders[1]?.id || '';
  expandedRaces = {};
  closeDrawer();
  render();
  scrollToTop();
}

function renderSidebar(){
  const d = D();
  const rounds = getRounds(d);
  if(!curRound || !d.rounds[curRound]) curRound = d.round_order[0] || '';
  if(!pkRiderA && d.riders[0]) pkRiderA = d.riders[0].id;
  if(!pkRiderB && d.riders[1]) pkRiderB = d.riders[1].id;

  const pillsHtml = BUNDLE.season_order.map(yr =>
    `<button class="season-pill ${yr===curSeason?'active':''}" onclick="selectSeason('${yr}')">${yr}</button>`
  ).join('');
  document.getElementById('seasonPills').innerHTML = pillsHtml;
  document.getElementById('mobileSeasonPills').innerHTML = pillsHtml;

  document.title = `WorldSSP ${d.season} · 多赛季成绩看板`;
  document.getElementById('sbTitle').textContent = `${d.season} 成绩统计`;
  document.getElementById('svRounds').textContent = d.total_rounds || rounds.length;
  document.getElementById('svRaces').textContent = d.total_races;
  document.getElementById('svRiders').textContent = d.total_riders;
  document.getElementById('subInfo').textContent = `${d.total_rounds_done}/${d.total_rounds || rounds.length}站 · ${d.total_races}场 · ${d.total_riders}车手`;
  document.getElementById('roundsNavLabel').textContent = `${d.season} 分站赛程`;

  const gen = BUNDLE.generated ? new Date(BUNDLE.generated) : new Date();
  const timeStr = isNaN(gen.getTime()) ? '—' : gen.toLocaleDateString('zh-CN');
  document.getElementById('sbFooter').innerHTML = `
    <div class="job-heartbeat">
      <span class="hb-dot"></span>
      <span>官方 API 自动同步</span>
      <span class="hb-meta">${timeStr}</span>
    </div>`;

  let h = '';
  rounds.forEach(rd => {
    const dotClass = rd.status==='FINISHED' ? 'finished' : (rd.status==='LIVE'||rd.status==='CURRENT') ? 'live' : 'upcoming';
    const isActive = rd.k===curRound && (curView==='races' || curView==='roundDetail');
    h += `<div class="round-item ${isActive?'active':''}" onclick="goRound('${rd.k}')">
      <span class="status-dot ${dotClass}"></span>
      <span class="nm">${flag(rd.country)} ${escH(rd.k)}</span>
      <span class="dt">${escH(rd.date||'')}</span>
    </div>`;
  });
  document.getElementById('roundList').innerHTML = h;
  document.querySelectorAll('.nav-item').forEach(n => n.classList.toggle('active', n.dataset.view===curView));
}

function render(){
  renderSidebar();
  syncHash();
  const c = document.getElementById('content');
  if(curView==='overview') c.innerHTML = viewOverview();
  else if(curView==='standings') c.innerHTML = viewStandings();
  else if(curView==='teams') c.innerHTML = viewTeams();
  else if(curView==='manufacturers') c.innerHTML = viewManufacturers();
  else if(curView==='races') c.innerHTML = viewRaces();
  else if(curView==='roundDetail') c.innerHTML = viewRoundDetail();
  else if(curView==='heatmap') c.innerHTML = viewHeatmap();
  else if(curView==='analytics') c.innerHTML = viewAnalytics();
  else if(curView==='rules') c.innerHTML = viewRules();
  afterRender();
}

function afterRender(){
  const c = document.getElementById('content');
  if(!c || !c.querySelectorAll) return;
  let idx = 0;
  c.querySelectorAll('.season-card, .hero-card, .timeline-card, .round-card, .rule-card, .pk-box, .card').forEach(el => {
    el.classList.add('anim-in');
    if(el.classList.contains('season-card') || el.classList.contains('hero-card') || el.classList.contains('round-card') || el.classList.contains('rule-card')){
      el.classList.add('spot-card');
    }
    el.style.setProperty('--stagger', Math.min(idx++, 14));
  });
  const actSeason = c.querySelector('.season-card.active');
  if(actSeason) actSeason.classList.add('bp-corners');
  const leadHero = c.querySelector('.hero-card.lead');
  if(leadHero) leadHero.classList.add('bp-corners');

  const raf = typeof requestAnimationFrame === 'function' ? requestAnimationFrame : (fn => fn());
  raf(() => {
    c.querySelectorAll('[data-w]').forEach(el => {
      el.style.width = el.dataset.w + '%';
    });
  });

  if(typeof requestAnimationFrame === 'function'){
    c.querySelectorAll('[data-count]').forEach(el => {
      const target = Number(el.dataset.count);
      if(!target || isNaN(target)) return;
      const start = performance.now();
      const dur = 420;
      const tick = now => {
        const t = Math.min((now - start) / dur, 1);
        const ease = 1 - Math.pow(1 - t, 3);
        el.textContent = Math.round(target * ease);
        if(t < 1) requestAnimationFrame(tick);
      };
      requestAnimationFrame(tick);
    });
  }
}

function renderSeasonCards(){
  let h = `<div class="season-cards">`;
  BUNDLE.season_order.forEach(yr => {
    const sd = BUNDLE.seasons[yr];
    const isCur = yr === curSeason;
    const isDone = sd.total_rounds > 0 && sd.total_rounds_done >= sd.total_rounds;
    const stHtml = isDone ? statusPill('FINISHED', '赛季已完赛') : (sd.total_rounds_done > 0 ? statusPill('LIVE', '赛季进行中') : statusPill('NOT-STARTED', '即将开启'));
    const champ = sd.riders[0];
    const topMfr = sd.manufacturers && sd.manufacturers[0];
    const firstRd = sd.rounds[sd.round_order[0]];
    const lastRd = sd.rounds[sd.round_order[sd.round_order.length - 1]];
    let footHtml = '';
    if(champ){
      footHtml = `<div class="sc-champ"><span>👑</span><span class="nm">${flag(champ.country)} #${champ.num||'-'} ${escH(champ.name)}</span>${motChip(champ.motorcycle)}</div>
        <div style="font-weight:700;color:var(--accent);white-space:nowrap">${champ.points} PTS${topMfr?' · '+escH(topMfr.name):''}</div>`;
    } else if(firstRd && lastRd){
      footHtml = `<div style="color:var(--sec)">揭幕 ${flag(firstRd.country)} ${escH(firstRd.date)}</div>
        <div style="color:var(--accent);font-weight:600">收官 ${flag(lastRd.country)} ${escH(lastRd.name)}</div>`;
    }
    h += `<div class="season-card ${isCur?'active':''}" onclick="selectSeason('${yr}')">
      <div class="sc-top">
        <div class="sc-year">${escH(yr)} 赛季 <span class="tag">${isCur?'当前查看':'点击切换'}</span></div>
        ${stHtml}
      </div>
      <div class="sc-metrics">
        <span>分站 <b>${sd.total_rounds_done}/${sd.total_rounds}</b></span>
        <span>正赛 <b>${sd.total_races} 场</b></span>
        <span>车手 <b>${sd.total_riders} 人</b></span>
      </div>
      <div class="sc-foot">${footHtml}</div>
    </div>`;
  });
  return h + `</div>`;
}

// ===== 概览 =====
function setRoundCardFilter(f){ roundCardFilter = f; render(); }
function setRoundLayout(m){ roundLayout = m; render(); }

function viewOverview(){
  const d = D();
  const rounds = getRounds(d);
  const racesByRound = getRacesByRound(d);
  const leader = d.riders[0];
  const topFl = [...d.riders].filter(r=>r.fastest_fl).sort((a,b)=>a.fastest_fl-b.fastest_fl)[0] || {};
  const mostWins = [...d.riders].sort((a,b)=>b.wins-a.wins)[0];
  const nextRd = rounds.find(r => r.status !== 'FINISHED');
  const nextDays = nextRd ? daysUntil(nextRd.date) : null;
  const countdownTxt = nextRd ? (nextDays !== null && nextDays > 0 ? `距 ${nextRd.k} 开赛 ${nextDays} 天` : (nextDays === 0 ? `${nextRd.k} 比赛日` : `下一站 ${nextRd.k}`)) : '全部完赛';

  let html = `<div class="page-title"><h2>${d.season} 赛季概览</h2><span class="cnt">WorldSSP 600cc</span></div>
    <div class="page-desc">世界超级摩托车锦标赛 · 共 ${d.total_rounds||rounds.length} 个分站，已完赛 ${d.total_rounds_done} 站 · 点击年份卡片可随时切换 2026 / 2027 赛季</div>`;

  html += renderSeasonCards();

  if(leader){
    html += `<div class="hero-grid">
      <div class="hero-card lead">
        <div class="crown">👑</div>
        <div style="flex:1;min-width:0"><div class="ti gold">${d.total_rounds_done >= d.total_rounds ? '年度总冠军' : '积分领跑'}</div>
          <div class="nm">${flag(leader.country)} #${leader.num} ${escH(leader.name)}</div>
          <div class="mt">${leader.team?`<span style="color:var(--sec2)">${escH(leader.team)}</span>`:''}${leader.team&&leader.motorcycle?' · ':''}${motChip(leader.motorcycle)}</div>
          <div class="mt">${leader.wins}胜 · ${leader.podiums}领奖台 · ${leader.poles||0}杆位 · 平均完赛P${leader.avg_pos||'—'}</div></div>
        <div style="text-align:right"><div style="font-size:30px;font-weight:800;color:var(--accent)" data-count="${leader.points}">${leader.points}</div><div style="font-size:11px;color:var(--sec)">PTS</div></div>
      </div>
      <div class="hero-card">
        <div class="ti blue">⚡赛季最快圈</div>
        <div class="nm" style="font-size:14px;margin-top:6px">${topFl.name?flag(topFl.country)+' '+escH(topFl.name):'—'}</div>
        <div class="mt">${topFl.team?`<span style="color:var(--sec2)">${escH(topFl.team)}</span>`:''}${topFl.team&&topFl.motorcycle?' · ':''}${motChip(topFl.motorcycle)}</div>
        <div class="mt">${fmtLap(topFl.fastest_fl)}</div>
      </div>
      <div class="hero-card">
        <div class="ti green">🏆最多胜场</div>
        <div class="nm" style="font-size:14px;margin-top:6px">${mostWins?flag(mostWins.country)+' '+escH(mostWins.name):'—'}</div>
        <div class="mt">${mostWins&&mostWins.team?`<span style="color:var(--sec2)">${escH(mostWins.team)}</span>`:''}${mostWins&&mostWins.team&&mostWins.motorcycle?' · ':''}${mostWins?motChip(mostWins.motorcycle):''}</div>
        <div class="mt">${mostWins?mostWins.wins:0} 场胜利</div>
      </div>
    </div>`;
  } else {
    html += `<div class="hero-grid">
      <div class="hero-card lead">
        <div class="crown">🏁</div>
        <div style="flex:1;min-width:0"><div class="ti gold">${d.season} 赛季即将开启</div>
          <div class="nm">${nextRd?`${flag(nextRd.country)} 揭幕战: ${escH(nextRd.name)}`:'赛历已发布'}</div>
          <div class="mt">${nextRd?`${escH(nextRd.date)} ~ ${escH(nextRd.end_date)} · 点击下方分站卡片可查看赛道与 2023-2026 历年冠军`:'等待官方赛程更新'}</div></div>
        <div style="text-align:right">${statusPill('NOT-STARTED', countdownTxt)}</div>
      </div>
      <div class="hero-card"><div class="ti blue">⚡赛季最快圈</div><div class="nm" style="font-size:14px;margin-top:6px">—</div><div class="mt">首站开赛后自动更新</div></div>
      <div class="hero-card"><div class="ti green">🏆最多胜场</div><div class="nm" style="font-size:14px;margin-top:6px">—</div><div class="mt">首站开赛后自动更新</div></div>
    </div>`;
  }

  const pct = rounds.length ? Math.round((d.total_rounds_done / rounds.length) * 100) : 0;
  html += `<div class="timeline-card">
    <div class="tl-head">
      <h3>🧭 ${d.season} 赛季赛程时间线 <span class="start-lights"><i></i><i></i><i></i><i></i><i></i></span></h3>
      <div style="display:flex;align-items:center;gap:8px">
        <button class="f-chip" onclick="setView('rules')">📜 查看 ${d.season} 官方规则解读</button>
        ${statusPill(d.total_rounds_done>=rounds.length?'FINISHED':(nextRd?'UPCOMING':'LIVE'), countdownTxt)}
      </div>
    </div>
    <div class="tl-progress-bar"><div class="tl-progress-fill" style="width:0%" data-w="${pct}"></div></div>
    <div class="tl-steps">`;
  rounds.forEach(rd => {
    const isDone = rd.status === 'FINISHED';
    const isNext = nextRd && nextRd.k === rd.k;
    const cls = isDone ? 'finished' : (isNext ? 'next' : '');
    const fn = (racesByRound[rd.k] && racesByRound[rd.k].length) ? `goRace('${rd.k}')` : `goRound('${rd.k}')`;
    html += `<div class="tl-step ${cls}" onclick="${fn}" title="${escH(rd.name)}">
      <div>${flag(rd.country)}</div>
      <div class="st-code">${escH(rd.k)}</div>
      <div class="st-dt">${escH((rd.date||'').slice(5))}</div>
    </div>`;
  });
  html += `</div></div>`;

  const shownRounds = rounds.filter(rd => {
    if(roundCardFilter === 'FINISHED') return rd.status === 'FINISHED';
    if(roundCardFilter === 'UPCOMING') return rd.status !== 'FINISHED';
    return true;
  });

  html += `<div class="card-hd" style="padding:4px 2px 12px;border:none">
    <h3>🏁 ${d.season} 年分站比赛</h3>
    <div style="display:flex;align-items:center;flex-wrap:wrap;gap:8px">
      <div class="seg-bar">
        <button class="seg-btn ${roundCardFilter==='ALL'?'active':''}" onclick="setRoundCardFilter('ALL')">全部 (${rounds.length})</button>
        <button class="seg-btn ${roundCardFilter==='FINISHED'?'active':''}" onclick="setRoundCardFilter('FINISHED')">已完赛</button>
        <button class="seg-btn ${roundCardFilter==='UPCOMING'?'active':''}" onclick="setRoundCardFilter('UPCOMING')">未开赛</button>
      </div>
      <div class="seg-bar">
        <button class="seg-btn ${roundLayout==='cards'?'active':''}" onclick="setRoundLayout('cards')">卡片</button>
        <button class="seg-btn ${roundLayout==='list'?'active':''}" onclick="setRoundLayout('list')">列表</button>
      </div>
    </div>
  </div>`;

  if(roundLayout === 'cards'){
    html += `<div class="round-cards-grid" style="margin-bottom:18px">`;
    shownRounds.forEach(rd => {
      const idx = rounds.findIndex(x => x.k === rd.k);
      const rcs = racesByRound[rd.k] || [];
      const r1 = rcs.find(r => r.race === 'RC1');
      const r2 = rcs.find(r => r.race === 'RC2');
      const w1 = r1 && r1.results.find(x => x.pos === 1);
      const w2 = r2 && r2.results.find(x => x.pos === 1);
      const clickFn = rcs.length ? `goRace('${rd.k}')` : `goRound('${rd.k}')`;
      html += `<div class="round-card" onclick="${clickFn}">
        <div class="rc-top">
          <div style="min-width:0">
            <div class="rc-title">${flag(rd.country)} R${idx+1} · ${escH(rd.name)}</div>
            <div class="rc-sub">${escH(rd.circuit)} · ${escH(rd.date)}</div>
          </div>
          ${statusPill(rd.status)}
        </div>`;
      if(rcs.length){
        html += `<div class="rc-races">
          <div class="rc-race-box"><div class="lbl">Race 1 冠军</div><div class="win">${w1?flag(w1.country)+' '+escH(w1.name):'—'}</div><div class="fl">${r1&&r1.fastest_lap_ms?'⚡ '+fmtLap(r1.fastest_lap_ms):''}</div></div>
          <div class="rc-race-box"><div class="lbl">Race 2 冠军</div><div class="win">${w2?flag(w2.country)+' '+escH(w2.name):'—'}</div><div class="fl">${r2&&r2.fastest_lap_ms?'⚡ '+fmtLap(r2.fastest_lap_ms):''}</div></div>
        </div>`;
      } else {
        const hasHist = BUNDLE.history && BUNDLE.history[rd.circuit_id || ''];
        html += `<div class="rc-upcoming-note"><span>未开赛 · 查看赛道档案</span><span style="color:var(--accent)">${hasHist?'含 2023-2026 历年战绩 →':'详情 →'}</span></div>`;
      }
      html += `</div>`;
    });
    html += `</div>`;
  } else {
    html += `<div class="card">`;
    shownRounds.forEach(rd => {
      const idx = rounds.findIndex(x => x.k === rd.k);
      const rcs = racesByRound[rd.k] || [];
      const r1 = rcs.find(r => r.race === 'RC1');
      const w1 = r1 && r1.results.find(x => x.pos === 1);
      const clickFn = rcs.length ? `goRace('${rd.k}')` : `goRound('${rd.k}')`;
      html += `<div class="tbl-row" style="grid-template-columns:36px 1fr 180px 90px" onclick="${clickFn}">
        <div style="color:var(--sec2);font-size:12px;font-weight:700">R${idx+1}</div>
        <div><div class="rdr-name">${flag(rd.country)} ${escH(rd.name)}</div><div class="rdr-sub">${escH(rd.circuit)} · ${escH(rd.date)}</div></div>
        <div style="font-size:12px;text-align:right">${w1?flag(w1.country)+' '+escH(w1.name):'<span style="color:var(--sec2)">未开赛</span>'}</div>
        <div style="text-align:right">${statusPill(rd.status)}</div>
      </div>`;
    });
    html += `</div>`;
  }

  if(d.riders.length){
    html += `<div class="card"><div class="card-hd"><h3>🏆 ${d.season} 车手积分榜 TOP 10</h3><span class="meta">官方积分 · 点击车手查看详情</span></div>`;
    d.riders.slice(0, 10).forEach((r, i) => {
      const pk = i < 3 ? ('p' + (i + 1)) : '';
      const teamTxt = r.team ? `<span style="color:var(--sec2)">${escH(r.team)}</span>` : '';
      const sep = teamTxt && r.motorcycle ? ' · ' : '';
      html += `<div class="tbl-row sb-row" onclick="openRider('${escH(r.id)}')">
        <div class="pos ${pk}">${i+1}</div>
        <div class="num-badge">${r.num||'-'}</div>
        <div style="min-width:0"><div class="rdr-name"><span class="fl">${flag(r.country)}</span>${escH(r.name)}</div>
          <div class="rdr-sub">${(teamTxt||r.motorcycle)?(teamTxt+sep+motChip(r.motorcycle)+' · '):''}<span class="w">${r.wins}胜</span> · ${r.podiums}台 · ${r.poles||0}杆</div></div>
        <div class="col-num muted">${r.starts}</div>
        <div class="col-num muted">${r.wins}</div>
        <div class="col-num accent">${r.points}</div>
      </div>`;
    });
    html += `</div>`;
  }
  return html;
}

// ===== 积分榜 + SVG 走势图 + 车队榜 + 车手 PK =====
function filterRiders(riders){
  const q = searchQuery.trim().toLowerCase();
  return riders.filter(r => {
    const brand = motBrand(r.motorcycle);
    if(mfrFilter !== 'ALL' && brand !== mfrFilter) return false;
    if(!q) return true;
    return (r.name||'').toLowerCase().includes(q)
      || String(r.num||'').includes(q)
      || (r.team||'').toLowerCase().includes(q);
  });
}
function renderFilterBar(riders){
  const brands = Array.from(new Set(riders.map(r => motBrand(r.motorcycle)).filter(Boolean)));
  let h = `<div class="filter-bar">
    <input class="search-input" type="search" placeholder="搜索车手姓名 / 车号 / 车队..." value="${escH(searchQuery)}" oninput="onSearchInput(this.value)">
    <div class="filter-chips">
      <button class="f-chip ${mfrFilter==='ALL'?'active':''}" onclick="setMfrFilter('ALL')">全部 (${riders.length})</button>`;
  brands.forEach(b => {
    h += `<button class="f-chip ${mfrFilter===b?'active':''}" onclick="setMfrFilter('${escH(b)}')">${escH(b)}</button>`;
  });
  return h + `</div></div>`;
}
function onSearchInput(val){ searchQuery = val; render(); const inp = document.querySelector('.search-input'); if(inp){ inp.focus(); inp.setSelectionRange(val.length, val.length); } }
function setMfrFilter(b){ mfrFilter = b; render(); }

function renderProgressionSVG(d){
  const prog = d.progression || [];
  if(!prog.length) return '';
  const rounds = d.round_order || [];
  const W = 720, H = 220, padL = 42, padR = 20, padT = 18, padB = 28;
  const maxY = Math.max(...prog.flatMap(p => p.series), 25);
  const stepX = rounds.length > 1 ? (W - padL - padR) / (rounds.length - 1) : 1;
  const yAt = v => padT + (H - padT - padB) * (1 - v / maxY);

  let grid = '';
  for(let k = 0; k <= 4; k++){
    const val = Math.round((maxY / 4) * k);
    const y = yAt(val);
    grid += `<line x1="${padL}" y1="${y}" x2="${W-padR}" y2="${y}" stroke="rgba(255,255,255,0.08)" stroke-dasharray="3,3"/>
      <text x="${padL-6}" y="${y+3}" fill="#63636a" font-size="10" text-anchor="end">${val}</text>`;
  }
  rounds.forEach((rd, idx) => {
    const x = padL + idx * stepX;
    grid += `<text x="${x}" y="${H-8}" fill="#98989f" font-size="10" text-anchor="middle">${escH(rd)}</text>`;
  });

  let paths = '';
  let leg = '';
  prog.forEach((p, idx) => {
    const col = CHART_COLORS[idx % CHART_COLORS.length];
    const pts = p.series.map((v, i) => `${(padL + i * stepX).toFixed(1)},${yAt(v).toFixed(1)}`).join(' ');
    paths += `<polyline class="svg-line" pathLength="100" fill="none" stroke="${col}" stroke-width="2.4" style="animation-delay:${idx*90}ms" points="${pts}"/>`;
    p.series.forEach((v, i) => {
      const x = (padL + i * stepX).toFixed(1), y = yAt(v).toFixed(1);
      paths += `<circle cx="${x}" cy="${y}" r="3" fill="${col}"><title>${escH(p.name)} · ${escH(rounds[i])}: ${v} pts</title></circle>`;
    });
    leg += `<span><i style="background:${col}"></i>#${p.num||'-'} ${escH(p.name)} (${p.series[p.series.length-1]||0})</span>`;
  });

  return `<div class="card"><div class="card-hd"><h3>📈 TOP 5 车手积分走势</h3><span class="meta">按分站累计积分变化</span></div>
    <div class="svg-chart-wrap">
      <svg viewBox="0 0 ${W} ${H}" style="width:100%;max-width:900px;height:auto;display:block">${grid}${paths}</svg>
      <div class="svg-legend">${leg}</div>
    </div></div>`;
}

function setPkRider(side, id){ if(side==='A') pkRiderA = id; else pkRiderB = id; render(); }
function startPkWith(id){
  const d = D();
  pkRiderA = id;
  pkRiderB = (d.riders.find(r => r.id !== id) || {}).id || '';
  closeDrawer();
  setView('standings');
}

function renderPkBox(d){
  if(d.riders.length < 2) return '';
  const rA = d.riders.find(r => r.id === pkRiderA) || d.riders[0];
  const rB = d.riders.find(r => r.id === pkRiderB) || d.riders[1];
  let h2hA = 0, h2hB = 0;
  d.races.forEach(rc => {
    const a = rc.results.find(x => x.id === rA.id);
    const b = rc.results.find(x => x.id === rB.id);
    if(a && b && a.pos && b.pos){
      if(a.pos < b.pos) h2hA++;
      else if(b.pos < a.pos) h2hB++;
    }
  });
  const opts = (selId) => d.riders.map(r =>
    `<option value="${escH(r.id)}" ${r.id===selId?'selected':''}>#${r.num||'-'} ${escH(r.name)} (${r.points} pts)</option>`
  ).join('');
  const row = (lbl, vA, vB, lowerBetter) => {
    const winA = lowerBetter ? (vA && (!vB || vA < vB)) : (vA > vB);
    const winB = lowerBetter ? (vB && (!vA || vB < vA)) : (vB > vA);
    return `<div class="pk-grid" style="padding:6px 0;border-bottom:1px solid var(--sep)">
      <div class="pk-val-l ${winA?'pk-win':''}">${vA}</div>
      <div class="pk-lbl">${lbl}</div>
      <div class="pk-val-r ${winB?'pk-win':''}">${vB}</div>
    </div>`;
  };
  return `<div class="pk-box">
    <div style="display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:8px;margin-bottom:12px">
      <h3 style="font-size:14px;font-weight:600">⚔️ 双车手 Head-to-Head PK 对比</h3>
      <span style="font-size:11px;color:var(--sec)">同场完赛胜负与核心数据对比</span>
    </div>
    <div class="pk-controls">
      <select class="pk-select" onchange="setPkRider('A', this.value)">${opts(rA.id)}</select>
      <span style="color:var(--accent);font-weight:800">VS</span>
      <select class="pk-select" onchange="setPkRider('B', this.value)">${opts(rB.id)}</select>
    </div>
    ${row('同场交锋胜场', h2hA, h2hB, false)}
    ${row('官方总积分', rA.points, rB.points, false)}
    ${row('分站胜场 / 领奖台', `${rA.wins} / ${rA.podiums}`, `${rB.wins} / ${rB.podiums}`, false)}
    ${row('Superpole 杆位', rA.poles||0, rB.poles||0, false)}
    ${row('平均完赛名次', rA.avg_pos||'—', rB.avg_pos||'—', true)}
    ${row('最高极速 (km/h)', rA.max_speed||'—', rB.max_speed||'—', false)}
  </div>`;
}

function viewStandings(){
  const d = D();
  let html = `<div class="page-title"><h2>${d.season} 车手积分榜</h2><span class="cnt">${d.riders.length} 位车手</span>${d.riders.length?`<button class="f-chip" onclick="exportStandingsCSV()">📥 导出积分榜 CSV</button>`:''}</div>
    <div class="page-desc">官方年度积分 · WorldSSP ${d.season} · 前 15 名完赛获分 (25-20-16-13-11-10-9-8-7-6-5-4-3-2-1)</div>`;
  if(!d.riders.length){
    return html + `<div class="empty-note">${d.season} 赛季尚未开赛，暂无车手、车队与制造商积分数据</div>`;
  }

  html += renderProgressionSVG(d);
  html += renderPkBox(d);
  html += renderFilterBar(d.riders);
  const filtered = filterRiders(d.riders);
  const rankMap = {};
  d.riders.forEach((r, i) => { rankMap[r.id] = i + 1; });

  html += `<div class="card"><div class="card-hd"><h3>完整排名</h3><span class="meta">显示 ${filtered.length}/${d.riders.length} 位车手 · 点击查看详情</span></div>`;
  html += `<div class="tbl-row head sb-row"><div>名次</div><div>#</div><div>车手</div><div class="col-num">出场</div><div class="col-num">胜/台</div><div class="col-num">积分</div></div>`;
  filtered.forEach(r => {
    const rank = rankMap[r.id];
    const pk = rank <= 3 ? ('p' + rank) : '';
    const teamMoto = r.team ? `<span style="color:var(--sec2)">${escH(r.team)}</span>` : '';
    const motoChip = motChip(r.motorcycle);
    const sep = teamMoto && motoChip ? ' · ' : '';
    html += `<div class="tbl-row sb-row" onclick="openRider('${escH(r.id)}')">
      <div class="pos ${pk}">${rank}</div>
      <div class="num-badge">${r.num||'-'}</div>
      <div style="min-width:0"><div class="rdr-name"><span class="fl">${flag(r.country)}</span>${escH(r.name)}</div>
        <div class="rdr-sub">${teamMoto||motoChip?(teamMoto+sep+motoChip+' · '):''}<span class="w">${r.wins}胜</span> · ${r.podiums}台 · ${r.poles||0}杆 · ${r.max_speed?r.max_speed+' km/h':'—'}</div></div>
      <div class="col-num muted">${r.starts}</div>
      <div class="col-num muted">${r.wins}/${r.podiums}</div>
      <div class="col-num accent">${r.points}</div>
    </div>`;
  });
  html += `</div>`;

  html += `<div class="cols-2">`;
  if(d.manufacturers && d.manufacturers.length){
    const mfs = d.manufacturers;
    const maxPts = Math.max(...mfs.map(m => m.points || 0), 1);
    html += `<div class="card"><div class="card-hd"><h3>🏭 ${d.season} 制造商积分榜</h3><span class="meta">官方厂商年度积分</span></div><div class="mfr-list">`;
    mfs.forEach((m, i) => {
      const pct = Math.round((m.points / maxPts) * 100);
      const pk = i < 3 ? ('p' + (i + 1)) : '';
      html += `<div class="mfr-row" style="cursor:pointer" onclick="openManufacturer('${escH(motBrand(m.name)||m.name)}')">
        <div class="mfr-rank ${pk}">${m.pos||i+1}</div>
        <div class="mfr-info">
          <div class="mfr-name">${motChip(m.name)}<span class="mfr-cn">${escH(CN_MFR[m.name]||'')}</span></div>
          <div class="mfr-bar-bg"><div class="mfr-bar ${motCls(m.name)}" style="width:0%" data-w="${pct}"></div></div>
        </div>
        <div class="mfr-pts">${m.points}</div>
      </div>`;
    });
    html += `</div></div>`;
  }
  if(d.teams && d.teams.length){
    html += `<div class="card"><div class="card-hd"><h3>🛡️ ${d.season} 车队积分榜</h3><span class="meta">点击车队查看详情</span></div>`;
    d.teams.slice(0, 12).forEach((t, i) => {
      const pk = i < 3 ? ('p' + (i + 1)) : '';
      html += `<div class="tbl-row" style="grid-template-columns:30px 1fr 60px 60px" onclick="openTeam('${escH(t.name)}')">
        <div class="pos ${pk}">${i+1}</div>
        <div style="min-width:0"><div class="rdr-name">${escH(t.name)}</div><div class="rdr-sub">${motChip(t.motorcycle)} · ${t.riders_count} 位车手</div></div>
        <div class="col-num muted">${t.wins}胜/${t.podiums}台</div>
        <div class="col-num accent">${t.points}</div>
      </div>`;
    });
    html += `</div>`;
  }
  html += `</div>`;
  return html;
}

// ===== 车队专栏 =====
function viewTeams(){
  const d = D();
  const teams = d.teams || [];
  let html = `<div class="page-title"><h2>${d.season} 车队专栏</h2><span class="cnt">${teams.length} 支车队</span></div>
    <div class="page-desc">按正赛完赛积分汇总车队表现、车手阵容、极速峰值与分站得分走势</div>`;
  if(!teams.length){
    return html + `<div class="empty-note">${d.season} 赛季尚未开赛，车队阵容与积分将在首站后更新</div>`;
  }

  const topTeam = teams[0];
  const spdTeam = [...teams].sort((a,b) => (b.max_speed||0) - (a.max_speed||0))[0];
  const relTeam = [...teams].filter(t => t.starts >= 8).sort((a,b) => a.dnf_rate - b.dnf_rate)[0] || topTeam;

  html += `<div class="hero-grid">
    <div class="hero-card lead">
      <div class="crown">🛡️</div>
      <div style="flex:1;min-width:0"><div class="ti gold">领跑车队</div>
        <div class="nm">${escH(topTeam.name)}</div>
        <div class="mt">${motChip(topTeam.motorcycle)} · ${topTeam.wins}胜 · ${topTeam.podiums}领奖台 · ${topTeam.poles||0}杆位</div></div>
      <div style="text-align:right"><div style="font-size:30px;font-weight:800;color:var(--accent)" data-count="${topTeam.points}">${topTeam.points}</div><div style="font-size:11px;color:var(--sec)">PTS</div></div>
    </div>
    <div class="hero-card">
      <div class="ti blue">🚀 最快极速车队</div>
      <div class="nm" style="font-size:14px;margin-top:6px">${escH(spdTeam.name)}</div>
      <div class="mt">${motChip(spdTeam.motorcycle)}</div>
      <div class="mt">${spdTeam.max_speed||'—'} km/h</div>
    </div>
    <div class="hero-card">
      <div class="ti green">🎯 最稳完赛车队</div>
      <div class="nm" style="font-size:14px;margin-top:6px">${escH(relTeam.name)}</div>
      <div class="mt">${motChip(relTeam.motorcycle)}</div>
      <div class="mt">退赛率 ${relTeam.dnf_rate}% (${relTeam.starts}场次)</div>
    </div>
  </div>`;

  const brands = Array.from(new Set(teams.map(t => motBrand(t.motorcycle)).filter(Boolean)));
  html += `<div class="filter-bar">
    <input class="search-input" type="search" placeholder="搜索车队名称或车手..." value="${escH(searchQuery)}" oninput="onSearchInput(this.value)">
    <div class="filter-chips">
      <button class="f-chip ${mfrFilter==='ALL'?'active':''}" onclick="setMfrFilter('ALL')">全部 (${teams.length})</button>`;
  brands.forEach(b => {
    html += `<button class="f-chip ${mfrFilter===b?'active':''}" onclick="setMfrFilter('${escH(b)}')">${escH(b)}</button>`;
  });
  html += `</div></div>`;

  const q = searchQuery.trim().toLowerCase();
  const filtered = teams.filter(t => {
    if(mfrFilter !== 'ALL' && motBrand(t.motorcycle) !== mfrFilter) return false;
    if(!q) return true;
    return t.name.toLowerCase().includes(q) || (t.roster||[]).some(r => (r.name||'').toLowerCase().includes(q));
  });

  html += `<div class="round-cards-grid">`;
  filtered.forEach(t => {
    const rank = teams.indexOf(t) + 1;
    const pk = rank <= 3 ? ('p' + rank) : '';
    const rosterHtml = (t.roster||[]).slice(0, 4).map(r =>
      `<span class="f-chip" onclick="event.stopPropagation();openRider('${escH(r.id)}')" title="点击查看车手">${flag(r.country)} #${r.num||'-'} ${escH(r.name)} (${r.points})</span>`
    ).join('');
    html += `<div class="round-card" onclick="openTeam('${escH(t.name)}')">
      <div class="rc-top">
        <div style="min-width:0">
          <div class="rc-title"><span class="pos ${pk}" style="margin-right:6px">#${rank}</span>${escH(t.name)}</div>
          <div class="rc-sub">${motChip(t.motorcycle)} · ${t.riders_count} 位车手</div>
        </div>
        <div style="text-align:right;font-weight:800;font-size:18px;color:var(--accent)">${t.points}<div style="font-size:9px;color:var(--sec2);font-weight:600">PTS</div></div>
      </div>
      <div class="sc-metrics" style="margin-bottom:0">
        <span>胜场 <b>${t.wins}</b></span>
        <span>领奖台 <b>${t.podiums}</b></span>
        <span>杆位 <b>${t.poles||0}</b></span>
        <span>极速 <b>${t.max_speed||'—'}</b></span>
        <span>退赛率 <b>${t.dnf_rate}%</b></span>
      </div>
      <div style="display:flex;flex-wrap:wrap;gap:5px;padding-top:8px;border-top:1px dashed var(--sep)">${rosterHtml}</div>
    </div>`;
  });
  html += `</div>`;
  return html;
}

function openTeam(teamName){
  const d = D();
  const t = (d.teams || []).find(x => x.name === teamName);
  if(!t) return;
  const rank = (d.teams || []).indexOf(t) + 1;
  let h = `<button class="dr-close" onclick="closeDrawer()">×</button>
    <div class="dr-header">
      <div class="nb">第 #${rank} 名车队 · ${escH(d.season)} WorldSSP</div>
      <div class="nm">🛡️ ${escH(t.name)}</div>
      <div class="ct">${motChip(t.motorcycle)} · 共 ${t.riders_count} 位参赛车手</div>
    </div>
    <div class="dr-stats">
      ${ds(t.points, '车队积分', 'accent')}
      ${ds(t.wins, '分站胜场', 'gold')}
      ${ds(t.podiums, '领奖台')}
      ${ds(t.poles||0, 'Superpole杆位')}
      ${ds(t.fl||0, '最快圈')}
      ${ds(t.max_speed||'—', '最高极速km/h')}
      ${ds(t.avg_pos?('P'+t.avg_pos):'—', '平均完赛')}
      ${ds(t.dnf_rate+'%', '退赛率')}
    </div>
    <div class="dr-section-t">车手阵容贡献</div>
    <div class="pr-grid">`;
  (t.roster || []).forEach(r => {
    h += `<div class="pr-row" style="grid-template-columns:1fr auto;cursor:pointer" onclick="openRider('${escH(r.id)}')">
      <div><div class="rnd">${flag(r.country)} #${r.num||'-'} ${escH(r.name)}</div><div class="rc">${r.starts}场 · ${r.wins}胜 · ${r.podiums}台</div></div>
      <div class="pp" style="color:var(--accent)">${r.points} PTS</div>
    </div>`;
  });
  h += `</div><div class="dr-section-t">分站积分产出</div><div class="pr-grid">`;
  (d.round_order || []).forEach((rd, idx) => {
    const pts = (t.round_pts && t.round_pts[idx]) || 0;
    const rInfo = d.rounds[rd] || {};
    h += `<div class="pr-row" style="grid-template-columns:1fr auto">
      <div><div class="rnd">${flag(rInfo.country)} ${escH(rd)}</div><div class="rc">${escH(rInfo.date||'')}</div></div>
      <div class="pp" style="color:${pts>0?'var(--accent)':'var(--sec2)'}">+${pts}</div>
    </div>`;
  });
  h += `</div>`;
  document.getElementById('drawerPanel').innerHTML = h;
  document.getElementById('drawer').classList.add('open');
}

// ===== 厂商专栏 =====
function renderMfrProgressionSVG(d, mfrs){
  const top5 = mfrs.slice(0, 5);
  if(!top5.length || !(d.round_order||[]).length) return '';
  const rounds = d.round_order;
  const W = 720, H = 210, padL = 42, padR = 20, padT = 18, padB = 28;
  const seriesList = top5.map(m => {
    let cum = 0;
    const pts = (m.round_pts || []).map(v => (cum += v));
    return { name: m.name, pts };
  });
  const maxY = Math.max(...seriesList.flatMap(s => s.pts), 25);
  const stepX = rounds.length > 1 ? (W - padL - padR) / (rounds.length - 1) : 1;
  const yAt = v => padT + (H - padT - padB) * (1 - v / maxY);

  let grid = '';
  for(let k = 0; k <= 4; k++){
    const val = Math.round((maxY / 4) * k);
    const y = yAt(val);
    grid += `<line x1="${padL}" y1="${y}" x2="${W-padR}" y2="${y}" stroke="rgba(255,255,255,0.08)" stroke-dasharray="3,3"/>
      <text x="${padL-6}" y="${y+3}" fill="#63636a" font-size="10" text-anchor="end">${val}</text>`;
  }
  rounds.forEach((rd, idx) => {
    grid += `<text x="${padL + idx * stepX}" y="${H-8}" fill="#98989f" font-size="10" text-anchor="middle">${escH(rd)}</text>`;
  });

  let paths = '', leg = '';
  seriesList.forEach((s, idx) => {
    const col = CHART_COLORS[idx % CHART_COLORS.length];
    const pts = s.pts.map((v, i) => `${(padL + i * stepX).toFixed(1)},${yAt(v).toFixed(1)}`).join(' ');
    paths += `<polyline class="svg-line" pathLength="100" fill="none" stroke="${col}" stroke-width="2.4" style="animation-delay:${idx*90}ms" points="${pts}"/>`;
    s.pts.forEach((v, i) => {
      paths += `<circle cx="${(padL + i * stepX).toFixed(1)}" cy="${yAt(v).toFixed(1)}" r="3" fill="${col}"><title>${escH(s.name)} · ${escH(rounds[i])}: ${v} pts</title></circle>`;
    });
    leg += `<span><i style="background:${col}"></i>${escH(s.name)} (${escH(CN_MFR[s.name]||'')})</span>`;
  });

  return `<div class="card"><div class="card-hd"><h3>📈 TOP 5 制造商积分走势</h3><span class="meta">按每场该品牌最佳完赛车手积分累计</span></div>
    <div class="svg-chart-wrap">
      <svg viewBox="0 0 ${W} ${H}" style="width:100%;max-width:900px;height:auto;display:block">${grid}${paths}</svg>
      <div class="svg-legend">${leg}</div>
    </div></div>`;
}

function viewManufacturers(){
  const d = D();
  const mfrs = d.mfr_matrix || [];
  let html = `<div class="page-title"><h2>${d.season} 厂商专栏</h2><span class="cnt">${mfrs.length} 家制造商</span></div>
    <div class="page-desc">官方制造商积分、参赛车型矩阵、极速峰值、合作车队与核心车手贡献</div>`;
  if(!mfrs.length){
    return html + `<div class="empty-note">${d.season} 赛季尚未开赛，厂商性能与积分数据将在首站后更新</div>`;
  }

  const topMfr = mfrs[0];
  const spdMfr = [...mfrs].sort((a,b) => (b.max_speed||0) - (a.max_speed||0))[0];
  const relMfr = [...mfrs].filter(m => m.starts >= 10).sort((a,b) => a.dnf_rate - b.dnf_rate)[0] || topMfr;

  html += `<div class="hero-grid">
    <div class="hero-card lead">
      <div class="crown">🏭</div>
      <div style="flex:1;min-width:0"><div class="ti gold">领跑制造商</div>
        <div class="nm">${escH(topMfr.name)} <span style="font-size:13px;color:var(--sec)">${escH(CN_MFR[topMfr.name]||'')}</span></div>
        <div class="mt">${motChip((topMfr.models&&topMfr.models[0])||topMfr.name)} · ${topMfr.wins}胜 · ${topMfr.podiums}领奖台 · ${topMfr.poles}杆位</div></div>
      <div style="text-align:right"><div style="font-size:30px;font-weight:800;color:var(--accent)" data-count="${topMfr.points}">${topMfr.points}</div><div style="font-size:11px;color:var(--sec)">PTS</div></div>
    </div>
    <div class="hero-card">
      <div class="ti blue">🚀 最快极速厂商</div>
      <div class="nm" style="font-size:14px;margin-top:6px">${escH(spdMfr.name)} ${escH(CN_MFR[spdMfr.name]||'')}</div>
      <div class="mt">${motChip((spdMfr.models&&spdMfr.models[0])||spdMfr.name)}</div>
      <div class="mt">${spdMfr.max_speed||'—'} km/h</div>
    </div>
    <div class="hero-card">
      <div class="ti green">🎯 最稳可靠厂商</div>
      <div class="nm" style="font-size:14px;margin-top:6px">${escH(relMfr.name)} ${escH(CN_MFR[relMfr.name]||'')}</div>
      <div class="mt">${motChip((relMfr.models&&relMfr.models[0])||relMfr.name)}</div>
      <div class="mt">退赛率 ${relMfr.dnf_rate}% (${relMfr.starts}场次)</div>
    </div>
  </div>`;

  html += renderMfrProgressionSVG(d, mfrs);

  html += `<div class="round-cards-grid">`;
  mfrs.forEach((m, idx) => {
    const rank = m.pos || (idx + 1);
    const pk = rank <= 3 ? ('p' + rank) : '';
    const ridersHtml = (m.top_riders || []).slice(0, 4).map(r =>
      `<span class="f-chip" onclick="event.stopPropagation();openRider('${escH(r.id)}')">${flag(r.country)} #${r.num||'-'} ${escH(r.name)} (${r.points})</span>`
    ).join('');
    html += `<div class="round-card" onclick="openManufacturer('${escH(m.name)}')">
      <div class="rc-top">
        <div style="min-width:0">
          <div class="rc-title"><span class="pos ${pk}" style="margin-right:6px">#${rank}</span>${motChip(m.name)} <span style="font-size:12px;color:var(--sec)">${escH(CN_MFR[m.name]||'')}</span></div>
          <div class="rc-sub">${escH((m.models||[]).join(' / ')||m.name)} · ${m.teams_count} 支车队 · ${m.riders_count} 位车手</div>
        </div>
        <div style="text-align:right;font-weight:800;font-size:18px;color:var(--accent)">${m.points}<div style="font-size:9px;color:var(--sec2);font-weight:600">PTS</div></div>
      </div>
      <div class="sc-metrics" style="margin-bottom:0;flex-wrap:wrap">
        <span>胜场 <b>${m.wins}</b></span>
        <span>领奖台 <b>${m.podiums}</b></span>
        <span>杆位 <b>${m.poles}</b></span>
        <span>极速 <b>${m.max_speed||'—'}</b></span>
        <span>均完赛 <b>${m.avg_pos?'P'+m.avg_pos:'—'}</b></span>
        <span>退赛率 <b>${m.dnf_rate}%</b></span>
      </div>
      <div style="display:flex;flex-wrap:wrap;gap:5px;padding-top:8px;border-top:1px dashed var(--sep)">${ridersHtml}</div>
    </div>`;
  });
  html += `</div>`;
  return html;
}

function openManufacturer(brandName){
  const d = D();
  const m = (d.mfr_matrix || []).find(x => x.name === brandName);
  if(!m) return;
  const rank = m.pos || ((d.mfr_matrix || []).indexOf(m) + 1);
  let h = `<button class="dr-close" onclick="closeDrawer()">×</button>
    <div class="dr-header">
      <div class="nb">第 #${rank} 名制造商 · ${escH(d.season)} WorldSSP</div>
      <div class="nm">🏭 ${escH(m.name)} ${escH(CN_MFR[m.name]||'')}</div>
      <div class="ct">${escH((m.models||[]).join(' / '))} · ${m.teams_count} 支车队 · ${m.riders_count} 位车手</div>
    </div>
    <div class="dr-stats">
      ${ds(m.points, '官方积分', 'accent')}
      ${ds(m.wins, '分站胜场', 'gold')}
      ${ds(m.podiums, '领奖台')}
      ${ds(m.poles, 'Superpole杆位')}
      ${ds(m.fl||0, '最快圈')}
      ${ds(m.max_speed||'—', '最高极速km/h')}
      ${ds(m.avg_pos?('P'+m.avg_pos):'—', '平均完赛')}
      ${ds(m.dnf_rate+'%', '退赛率')}
    </div>
    <div class="dr-section-t">合作车队 (${m.teams_count})</div>
    <div class="pr-grid">`;
  (m.teams || []).forEach(tm => {
    h += `<div class="pr-row" style="grid-template-columns:1fr auto;cursor:pointer" onclick="openTeam('${escH(tm)}')">
      <div class="rnd">🛡️ ${escH(tm)}</div>
      <div style="font-size:11px;color:var(--accent)">查看 →</div>
    </div>`;
  });
  h += `</div><div class="dr-section-t">核心车手贡献</div><div class="pr-grid">`;
  (m.top_riders || []).forEach(r => {
    h += `<div class="pr-row" style="grid-template-columns:1fr auto;cursor:pointer" onclick="openRider('${escH(r.id)}')">
      <div><div class="rnd">${flag(r.country)} #${r.num||'-'} ${escH(r.name)}</div><div class="rc">${r.wins}胜 · ${r.podiums}台</div></div>
      <div class="pp" style="color:var(--accent)">${r.points} PTS</div>
    </div>`;
  });
  h += `</div><div class="dr-section-t">分站制造商积分</div><div class="pr-grid">`;
  (d.round_order || []).forEach((rd, idx) => {
    const pts = (m.round_pts && m.round_pts[idx]) || 0;
    const rInfo = d.rounds[rd] || {};
    h += `<div class="pr-row" style="grid-template-columns:1fr auto">
      <div><div class="rnd">${flag(rInfo.country)} ${escH(rd)}</div><div class="rc">${escH(rInfo.date||'')}</div></div>
      <div class="pp" style="color:${pts>0?'var(--accent)':'var(--sec2)'}">+${pts}</div>
    </div>`;
  });
  h += `</div>`;
  document.getElementById('drawerPanel').innerHTML = h;
  document.getElementById('drawer').classList.add('open');
}

// ===== 比赛成绩 (含极速、发车位、净超车、排序、统一顶栏切换) =====
function setRaceSort(col){
  if(raceSort.col === col) raceSort.asc = !raceSort.asc;
  else { raceSort.col = col; raceSort.asc = (col !== 'speed' && col !== 'gain'); }
  render();
}
function sortedResults(results){
  const list = [...results];
  const dir = raceSort.asc ? 1 : -1;
  list.sort((a, b) => {
    if(raceSort.col === 'grid') return ((a.grid||999) - (b.grid||999)) * dir;
    if(raceSort.col === 'gain') return ((a.gain ?? -999) - (b.gain ?? -999)) * dir;
    if(raceSort.col === 'speed') return ((a.top_speed||0) - (b.top_speed||0)) * dir;
    if(raceSort.col === 'fl') return ((a.fl_ms||99999999) - (b.fl_ms||99999999)) * dir;
    return ((a.pos||999) - (b.pos||999)) * dir;
  });
  return list;
}

function renderRoundTopTabs(d, rcs, activeTab){
  return `<div class="seg-bar" style="margin-bottom:14px">
    <button class="seg-btn ${activeTab==='detail'?'active':''}" onclick="goRound('${escH(curRound)}')">📍 赛道档案 & 历史</button>
    ${rcs.find(r=>r.race==='RC1')?`<button class="seg-btn ${activeTab==='RC1'?'active':''}" onclick="curRaceTab='RC1';goRace('${escH(curRound)}')">🏁 Race 1</button>`:''}
    ${rcs.find(r=>r.race==='RC2')?`<button class="seg-btn ${activeTab==='RC2'?'active':''}" onclick="curRaceTab='RC2';goRace('${escH(curRound)}')">🏁 Race 2</button>`:''}
  </div>`;
}

function avgLapSpeed(lengthM, lapMs){
  if(!lengthM || !lapMs) return '';
  return ((lengthM / 1000) / (lapMs / 3600000)).toFixed(1) + ' km/h';
}
function priorTrackBestMs(circuitId, curYear){
  const hist = BUNDLE.history && BUNDLE.history[circuitId || ''];
  if(!hist) return null;
  let best = null;
  Object.keys(hist).forEach(yr => {
    if(Number(yr) >= Number(curYear)) return;
    (hist[yr] || []).forEach(rc => {
      if(rc.fl_ms && (best === null || rc.fl_ms < best)) best = rc.fl_ms;
    });
  });
  return best;
}

function downloadCSV(filename, rows){
  const esc = v => '"' + String(v == null ? '' : v).replace(/"/g, '""') + '"';
  const csv = '\uFEFF' + rows.map(r => r.map(esc).join(',')).join('\n');
  const blob = new Blob([csv], { type:'text/csv;charset=utf-8;' });
  const a = document.createElement('a');
  a.href = URL.createObjectURL(blob);
  a.download = filename;
  a.click();
}
function exportStandingsCSV(){
  const d = D();
  const rows = [['名次','车号','车手','国家','车队','赛车','官方积分','胜场','领奖台','杆位','最快圈','最高极速km/h','平均完赛','退赛']];
  d.riders.forEach((r, i) => rows.push([i+1, r.num||'', r.name, r.country, r.team, r.motorcycle, r.points, r.wins, r.podiums, r.poles||0, r.fl, r.max_speed||'', r.avg_pos||'', r.dnf]));
  downloadCSV(`worldssp_${d.season}_standings.csv`, rows);
}
function exportRaceCSV(rk){
  const d = D();
  const race = d.races.find(r => r.rk === rk);
  if(!race) return;
  const rows = [['名次','发车位','净超车','车号','车手','国家','车队','赛车','圈数','完赛时间','差距','极速km/h','最快圈','状态']];
  race.results.forEach(r => rows.push([r.pos||'', r.grid||'', r.gain??'', r.num||'', r.name, r.country, r.team, r.motorcycle, r.laps||'', fmtTime(r.time_ms), fmtGap(r.gap_ms), r.top_speed||'', fmtLap(r.fl_ms), r.status]));
  downloadCSV(`worldssp_${d.season}_${rk}.csv`, rows);
}
function copyRaceRecap(rk){
  const d = D();
  const race = d.races.find(r => r.rk === rk);
  if(!race) return;
  const podium = race.results.slice(0, 3).map((r, i) => `${['🥇','🥈','🥉'][i]} #${r.num} ${r.name} (${r.motorcycle||r.team||'-'})`).join('\n');
  const mover = [...race.results].filter(r => r.gain != null).sort((a, b) => b.gain - a.gain)[0];
  const txt = `【${d.season} WorldSSP ${race.round_name} ${RACE_LABELS[race.race]||race.race}】\n${podium}\n⚡ 最快圈: ${fmtLap(race.fastest_lap_ms)} (${race.fastest_lap_rider||'—'})${race.top_speed?`\n🚀 最高极速: ${race.top_speed} km/h (${race.top_speed_rider||'—'})`:''}${mover&&mover.gain>0?`\n🔥 最佳超车: #${mover.num} ${mover.name} (P${mover.grid} → P${mover.pos}, +${mover.gain})`:''}`;
  if(navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(txt).catch(()=>{});
  const btn = document.getElementById('recapBtn');
  if(btn){ btn.textContent = '✅ 已复制战报'; setTimeout(() => { btn.textContent = '📋 复制本场战报'; }, 1800); }
}

function viewRaces(){
  const d = D();
  const rd = d.rounds[curRound];
  if(!rd) return `<div class="empty-note">暂无分站数据</div>`;
  const racesByRound = getRacesByRound(d);
  const rcs = racesByRound[curRound] || [];
  const cur = rcs.find(r => r.race === curRaceTab) || rcs[0];
  const cir = d.circuits ? d.circuits[rd.circuit_id || ''] : null;
  const priorBest = priorTrackBestMs(rd.circuit_id, d.season);
  let html = `<div class="page-title"><h2>${d.season} 比赛成绩</h2><span class="cnt">${flag(rd.country)} ${escH(rd.name)}</span>${statusPill(rd.status)}</div>
    <div class="page-desc">${escH(rd.circuit)} · ${escH(rd.country)} · 支持键盘 ← / → 切换分站</div>`;
  html += renderRoundTopTabs(d, rcs, cur ? cur.race : 'RC1');
  if(!cur) return html + `<div class="empty-note">该分站尚未开赛或暂无比赛数据</div>`;

  const brokeRecord = priorBest && cur.fastest_lap_ms && cur.fastest_lap_ms < priorBest;
  const lapSpd = cir && cur.fastest_lap_ms ? avgLapSpeed(cir.length_m, cur.fastest_lap_ms) : '';
  html += `<div class="race-meta-bar">
    <div><div style="font-size:11px;color:var(--sec)">${escH(rd.name)} · ${escH(cur.date)}</div>
      <div style="font-size:13px;color:var(--sec);margin-top:2px">${cur.results.length} 位车手参赛 · 点击列头可排序</div></div>
    <div style="display:flex;gap:8px;flex-wrap:wrap;align-items:center">
      <span class="fl-badge">⚡ 最快圈 ${fmtLap(cur.fastest_lap_ms)}${lapSpd?' ('+lapSpd+')':''} · ${escH(cur.fastest_lap_rider||'—')}</span>
      ${brokeRecord?`<span class="fl-badge" style="background:rgba(255,214,10,0.18);color:var(--gold)">🏆 破历年赛道纪录</span>`:''}
      ${cur.top_speed?`<span class="fl-badge" style="background:rgba(10,132,255,0.14);color:var(--blue)">🚀 极速 ${cur.top_speed} km/h (${escH(cur.top_speed_rider||'—')})</span>`:''}
      <button class="f-chip" onclick="exportRaceCSV('${escH(cur.rk)}')">📥 导出 CSV</button>
      <button class="f-chip" id="recapBtn" onclick="copyRaceRecap('${escH(cur.rk)}')">📋 复制本场战报</button>
    </div>
  </div>`;

  const th = (col, lbl, align='right') => {
    const act = raceSort.col === col;
    const arr = act ? (raceSort.asc ? ' ↑' : ' ↓') : '';
    return `<div class="sort-th ${act?'active':''}" style="text-align:${align}" onclick="setRaceSort('${col}')">${lbl}${arr}</div>`;
  };

  html += `<div class="card"><div class="tbl-wrap"><div class="tbl-row head race-row">
    ${th('pos','名次','center')}<div>#</div><div>车手</div><div>车队 / 赛车</div>
    ${th('grid','发车','center')}${th('gain','超车','center')}<div>圈数</div>
    <div class="col-num">完赛时间</div><div class="gap-cell">差距</div>${th('speed','极速')}${th('fl','最快圈')}
  </div>`;
  sortedResults(cur.results).forEach(r => {
    const pos = r.pos;
    const notClassified = r.status !== 'Classified' && pos > 20;
    const pk = pos===1?'p1':pos===2?'p2':pos===3?'p3':(notClassified?'dnf':'');
    const posTxt = notClassified ? escH((r.status||'DNF').substr(0,3).toUpperCase()) : pos;
    const isFl = r.fl_pos === 1;
    const gainHtml = r.gain == null ? '<div class="gain-zero">—</div>'
      : r.gain > 0 ? `<div class="gain-pos">+${r.gain}</div>`
      : r.gain < 0 ? `<div class="gain-neg">${r.gain}</div>`
      : `<div class="gain-zero">0</div>`;
    const teamLine = r.team ? `<div class="tm-team">${escH(r.team)}</div>` : '';
    const motoLine = r.motorcycle ? `<div class="tm-moto">${motChip(r.motorcycle)}</div>` : '';
    const teamCell = (teamLine || motoLine) ? `<div class="tm-cell">${teamLine}${motoLine}</div>` : '<span style="color:var(--sec2)">—</span>';
    html += `<div class="tbl-row race-row" onclick="openRider('${escH(r.id)}')">
      <div class="pos ${pk}">${posTxt}</div>
      <div class="num-badge">${r.num||'-'}</div>
      <div style="min-width:0"><div class="rdr-name"><span class="fl">${flag(r.country)}</span>${escH(r.name)}</div></div>
      <div class="tm-col">${teamCell}</div>
      <div style="text-align:center;color:var(--sec);font-size:11px">${r.grid?('P'+r.grid):'—'}</div>
      ${gainHtml}
      <div class="col-num muted">${r.laps||'—'}</div>
      <div class="col-num">${notClassified?'—':fmtTime(r.time_ms)}</div>
      <div class="gap-cell">${fmtGap(r.gap_ms)}</div>
      <div class="col-num muted" style="font-size:11px">${r.top_speed?r.top_speed:'—'}</div>
      <div class="fl-cell ${isFl?'best':''}">${isFl?'⚡ ':''}${fmtLap(r.fl_ms)}</div>
    </div>`;
  });
  html += `</div></div>`;
  return html;
}

// ===== 分站详情 =====
function toggleExpandRace(rk){ expandedRaces[rk] = !expandedRaces[rk]; render(); }

function viewRoundDetail(){
  const d = D();
  const rd = d.rounds[curRound];
  if(!rd) return '<div class="empty-note">分站数据不可用</div>';
  const cir = d.circuits ? d.circuits[rd.circuit_id || ''] : null;
  const hist = BUNDLE.history ? BUNDLE.history[rd.circuit_id || ''] : null;
  const rcs = getRacesByRound(d)[curRound] || [];

  let html = `<div class="page-title"><h2>${escH(rd.name||curRound)}</h2><span class="cnt">${flag(rd.country)} ${escH(rd.circuit||'')}</span>${statusPill(rd.status)}</div>
    <div class="rd-date">${escH(rd.date||'')}${(rd.end_date&&rd.end_date!==rd.date)?' ~ '+escH(rd.end_date):''} · 支持键盘 ← / → 切换分站</div>`;
  html += renderRoundTopTabs(d, rcs, 'detail');

  if(cir){
    const lenKm = cir.length_m ? (cir.length_m/1000).toFixed(3)+' km' : '—';
    html += `<div class="rd-grid">
      <div class="card"><div class="big-label">赛道长度</div><div class="big-val">${lenKm}</div><div class="big-sub">${escH(cir.name||'')}</div></div>
      <div class="card"><div class="big-label">地点</div><div class="big-val">${escH(cir.locality||'—')}</div><div class="big-sub">${flag(cir.country||rd.country)} ${escH(cir.country||rd.country||'')}</div></div>
      <div class="card"><div class="big-label">${d.season} 比赛状态</div><div class="big-val">${rcs.length?rcs.length+' 场':'未开赛'}</div><div class="big-sub">${rcs.length?'点击上方标签查看完整正赛表':'等待官方开赛'}</div></div>
    </div>`;
  }

  if(hist){
    const years = Object.keys(hist).sort().reverse();
    if(years.length){
      html += `<div class="card"><div class="card-hd"><h3>🏆 历年冠军 (2023-2026)</h3><span class="meta">${cir?escH(cir.name)+' 赛道':''}</span></div>
        <div class="hist-row head"><div>年份</div><div>Race 1 冠军 / 最快圈</div><div>Race 2 冠军 / 最快圈</div></div>`;
      years.forEach(yr => {
        const races = hist[yr];
        const r1 = races.find(r => r.race === 'RC1') || {};
        const r2 = races.find(r => r.race === 'RC2') || {};
        const fl1 = r1.fl_ms ? fmtLap(r1.fl_ms) : '';
        const fl2 = r2.fl_ms ? fmtLap(r2.fl_ms) : '';
        const sp1 = (cir && r1.fl_ms) ? ' · ' + avgLapSpeed(cir.length_m, r1.fl_ms) : '';
        const sp2 = (cir && r2.fl_ms) ? ' · ' + avgLapSpeed(cir.length_m, r2.fl_ms) : '';
        const fl1r = r1.fl_rider ? ' (' + escH(r1.fl_rider) + ')' : '';
        const fl2r = r2.fl_rider ? ' (' + escH(r2.fl_rider) + ')' : '';
        html += `<div class="hist-row">
          <div class="hist-year">${escH(yr)}</div>
          <div><div class="hist-race">${r1.winner?escH(r1.winner):'—'}</div><div class="hist-fl">${fl1?('⚡ '+fl1+sp1+fl1r):''}</div></div>
          <div><div class="hist-race">${r2.winner?escH(r2.winner):'—'}</div><div class="hist-fl">${fl2?('⚡ '+fl2+sp2+fl2r):''}</div></div>
        </div>`;
      });
      html += `</div>`;
    }
  }

  if(rcs.length){
    html += `<div class="card-hd" style="padding:0 4px 12px;border:none"><h3>🏁 ${d.season} 年比赛结果摘要</h3></div><div class="cols-2">`;
    rcs.forEach(race => {
      const raceLabel = race.race==='RC1'?'Race 1':'Race 2';
      const isExp = !!expandedRaces[race.rk];
      const shown = isExp ? race.results : race.results.slice(0, 10);
      html += `<div class="card"><div class="card-hd"><h3>${raceLabel}</h3><span class="meta">${escH(race.date||'')} · ${race.results.length} 人</span></div>`;
      if(race.fastest_lap_ms){
        html += `<div style="padding:8px 14px;display:flex;gap:10px;border-bottom:1px solid var(--sep)">
          <div style="flex:1;text-align:center;background:var(--card-2);border-radius:8px;padding:8px">
            <div style="font-size:9px;color:var(--gold)">🥇 冠军</div>
            <div style="font-size:12px;font-weight:700;margin-top:2px">${race.results[0]?flag(race.results[0].country)+' '+escH(race.results[0].name):'—'}</div>
          </div>
          <div style="flex:1;text-align:center;background:var(--card-2);border-radius:8px;padding:8px">
            <div style="font-size:9px;color:var(--sec2)">⚡ 全场最快</div>
            <div style="font-size:12px;font-weight:700;margin-top:2px;color:var(--accent)">${fmtLap(race.fastest_lap_ms)}</div>
            <div style="font-size:10px;color:var(--sec)">${race.fastest_lap_rider?escH(race.fastest_lap_rider):''}</div>
          </div>
        </div>`;
      }
      html += `<div class="tbl-row head" style="grid-template-columns:30px 28px 1fr 44px 66px 58px;padding:5px 14px">
        <div>名次</div><div>#</div><div>车手 / 赛车</div><div class="col-num">圈数</div><div class="gap-cell">差距</div><div class="fl-cell">最快圈</div></div>`;
      shown.forEach(r => {
        const pk = r.pos===1?'p1':r.pos===2?'p2':r.pos===3?'p3':'';
        const isFl = r.fl_pos === 1;
        const teamLine = r.team ? `<span style="color:var(--sec2);font-size:10px">${escH(r.team)}</span>` : '';
        const motoLine = r.motorcycle ? motChip(r.motorcycle) : '';
        const nameSub = (teamLine||motoLine) ? `<div style="display:flex;align-items:center;flex-wrap:wrap;gap:4px;margin-top:1px">${teamLine}${teamLine&&motoLine?' · ':''}${motoLine}</div>` : '';
        html += `<div class="tbl-row" style="grid-template-columns:30px 28px 1fr 44px 66px 58px;padding:5px 14px" onclick="openRider('${escH(r.id)}')">
          <div class="pos ${pk}">${r.pos}</div>
          <div class="num-badge" style="width:24px;height:22px;font-size:10px">${r.num||'-'}</div>
          <div style="min-width:0"><div style="font-size:12px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap"><span class="fl">${flag(r.country)}</span>${escH(r.name)}</div>${nameSub}</div>
          <div class="col-num muted" style="font-size:11px">${r.laps||'—'}</div>
          <div class="gap-cell" style="font-size:11px">${fmtGap(r.gap_ms)}</div>
          <div class="fl-cell ${isFl?'best':''}" style="font-size:11px">${isFl?'⚡ ':''}${fmtLap(r.fl_ms)}</div>
        </div>`;
      });
      if(race.results.length > 10){
        html += `<button class="expand-btn" onclick="toggleExpandRace('${escH(race.rk)}')">${isExp?'▲ 收起至前 10 名':`▼ 展开全部 ${race.results.length} 名车手`}</button>`;
      }
      html += `</div>`;
    });
    html += `</div>`;
  } else {
    html += `<div class="empty-note">该分站 ${d.season} 赛季比赛尚未开始，敬请期待</div>`;
  }
  return html;
}

// ===== 热力图 (首列吸顶 + 图例联动高亮) =====
function toggleHmLegend(cls){ hmHighlight = (hmHighlight === cls ? '' : cls); render(); }

function viewHeatmap(){
  const d = D();
  const rounds = getRounds(d);
  const ncol = rounds.length;
  let html = `<div class="page-title"><h2>${d.season} 赛季全景</h2><span class="cnt">${d.riders.length} 位车手</span></div>
    <div class="page-desc">每场比赛完赛位置热力图 · 首列吸顶固定 · 点击底部图例可高亮对应名次</div>`;
  if(!d.riders.length){
    return html + `<div class="empty-note">${d.season} 赛季尚未开赛，热力图将在首站完赛后生成</div>`;
  }
  html += renderFilterBar(d.riders);
  const top = filterRiders(d.riders).slice(0, 30);
  html += `<div class="heatmap-card"><div class="heatmap-wrap"><div class="heatmap" style="--ncol:${ncol*2}">`;
  html += `<div class="hm-head"><div class="hm-lbl" style="font-weight:700;color:var(--sec2)">车手</div>`;
  rounds.forEach(rd => { html += `<div class="hm-hd-grp" style="grid-column:span 2">${flag(rd.country)} ${escH(rd.k)}</div>`; });
  html += `</div>`;
  top.forEach(r => {
    const tm = [r.team, r.motorcycle].filter(Boolean).join(' · ');
    html += `<div class="hm-body-row"><div class="hm-lbl" onclick="openRider('${escH(r.id)}')" title="${escH(tm)}">${motDot(r.motorcycle)}${flag(r.country)} ${escH(r.name)} <span style="color:var(--sec2);font-size:10px">#${r.num}</span></div>`;
    rounds.forEach(rd => {
      ['RC1','RC2'].forEach(rt => {
        const rk = rd.k + '_' + rt;
        const pr = r.per_race[rk];
        let cls='empty', txt='–';
        if(pr){
          const p = pr.pos;
          if(pr.status!=='Classified'&&p>20){ cls='dnf'; txt='×'; }
          else if(p===1){cls='p1';txt='1';}
          else if(p===2){cls='p2';txt='2';}
          else if(p===3){cls='p3';txt='3';}
          else if(p<=6){cls='p4t6';txt=p;}
          else if(p<=10){cls='p7t10';txt=p;}
          else {cls='p11p';txt=p;}
        }
        const dimCls = (hmHighlight && hmHighlight !== cls) ? 'dim' : '';
        html += `<div class="hm-cell ${cls} ${dimCls}" title="${escH(r.name)} · ${escH(rd.k)} ${rt} · ${pr?('P'+pr.pos):'未参赛'}" onclick="openRider('${escH(r.id)}')">${txt}</div>`;
      });
    });
    html += `</div>`;
  });
  html += `</div></div>`;
  const legItems = [
    ['p1','var(--gold)','冠军'],['p2','var(--silver)','亚军'],['p3','var(--bronze)','季军'],
    ['p4t6','#0a8a0a','4-6'],['p7t10','#3a6b3a','7-10'],['p11p','#2c2c2e','10+'],
    ['dnf','#5c1f1c','退赛'],['empty','#111113','未参赛']
  ];
  html += `<div class="legend">`;
  legItems.forEach(([c, bg, lbl]) => {
    html += `<button class="legend-btn ${hmHighlight===c?'active':''}" onclick="toggleHmLegend('${c}')"><i style="background:${bg}"></i>${lbl}</button>`;
  });
  html += `</div></div>`;
  return html;
}

// ===== 深度分析与专项榜单 =====
function viewAnalytics(){
  const d = D();
  let html = `<div class="page-title"><h2>${d.season} 深度分析与专项榜单</h2><span class="cnt">BoP · 超车 · 内战 · 稳定性</span></div>
    <div class="page-desc">基于已采集的发车位、完赛名次、极速、最快圈与车队数据自动聚合计算</div>`;
  if(!d.races.length){
    return html + `<div class="empty-note">${d.season} 赛季尚未开赛，深度分析将在首站正赛后自动生成</div>`;
  }

  const mfr = d.mfr_matrix || [];
  const aw = d.awards || {};
  const h2h = d.teammate_h2h || [];

  // 1) 厂商 BoP 实战性能矩阵
  if(mfr.length){
    html += `<div class="card"><div class="card-hd"><h3>⚖️ 厂商 BoP 实战性能矩阵</h3><span class="meta">直道极速 vs 排位/正赛名次 vs 机械稳定性</span></div>
      <div class="tbl-wrap"><div class="tbl-row head" style="grid-template-columns:120px 52px 58px 58px 66px 72px 72px 62px 62px;min-width:660px">
        <div>厂商</div><div class="col-num">胜场</div><div class="col-num">领奖台</div><div class="col-num">杆位</div>
        <div class="col-num">均发车</div><div class="col-num">均完赛</div><div class="col-num">极速峰值</div><div class="col-num">均极速</div><div class="col-num">退赛率</div>
      </div>`;
    mfr.forEach(m => {
      html += `<div class="tbl-row" style="grid-template-columns:120px 52px 58px 58px 66px 72px 72px 62px 62px;min-width:660px;cursor:default">
        <div>${motChip(m.name)}</div>
        <div class="col-num accent">${m.wins}</div>
        <div class="col-num">${m.podiums}</div>
        <div class="col-num">${m.poles}</div>
        <div class="col-num muted">${m.avg_grid?'P'+m.avg_grid:'—'}</div>
        <div class="col-num">${m.avg_pos?'P'+m.avg_pos:'—'}</div>
        <div class="col-num" style="color:var(--blue);font-weight:700">${m.max_speed||'—'}</div>
        <div class="col-num muted">${m.avg_speed||'—'}</div>
        <div class="col-num" style="color:${m.dnf_rate>20?'var(--danger)':'var(--sec)'}">${m.dnf_rate}%</div>
      </div>`;
    });
    html += `</div></div>`;
  }

  // 2) 年度专项荣誉榜 (超车王 + 单场最大逆转 + 稳定性)
  html += `<div class="cols-2">`;
  if(aw.overtake && aw.overtake.length){
    const bc = aw.best_comeback;
    html += `<div class="card"><div class="card-hd"><h3>🔥 年度超车王 (Grid → Finish)</h3><span class="meta">累计净超车名次</span></div>`;
    if(bc){
      html += `<div style="padding:10px 18px;background:rgba(48,209,88,0.08);border-bottom:1px solid var(--sep);font-size:12px">
        🌟 单场最大逆转: <b>${flag(bc.country)} ${escH(bc.name)}</b> · ${escH(bc.round)} ${RACE_LABELS[bc.race]||bc.race} (P${bc.grid} → P${bc.pos}, <span style="color:var(--ssp-bright);font-weight:700">+${bc.gain}</span>)
      </div>`;
    }
    aw.overtake.slice(0, 8).forEach((r, i) => {
      html += `<div class="tbl-row" style="grid-template-columns:28px 1fr 90px 60px" onclick="openRider('${escH(r.id)}')">
        <div class="pos ${i<3?'p'+(i+1):''}">${i+1}</div>
        <div class="rdr-name">${flag(r.country)} #${r.num||'-'} ${escH(r.name)}</div>
        <div class="col-num muted" style="font-size:11px">P${r.avg_grid}→P${r.avg_pos}</div>
        <div class="col-num" style="color:${r.net_gain>0?'var(--ssp-bright)':'var(--danger)'};font-weight:700">${r.net_gain>0?'+'+r.net_gain:r.net_gain}</div>
      </div>`;
    });
    html += `</div>`;
  }

  if(aw.consistency && aw.consistency.length){
    html += `<div class="card"><div class="card-hd"><h3>🎯 完赛稳定性 & 发力区间</h3><span class="meta">至少出场 6 次 · 最快圈出现进度%</span></div>`;
    aw.consistency.slice(0, 8).forEach((r, i) => {
      html += `<div class="tbl-row" style="grid-template-columns:28px 1fr 78px 66px" onclick="openRider('${escH(r.id)}')">
        <div class="pos ${i<3?'p'+(i+1):''}">${i+1}</div>
        <div><div class="rdr-name">${flag(r.country)} #${r.num||'-'} ${escH(r.name)}</div><div class="rdr-sub">${r.starts}场 · ${r.dnf}退赛 · 均P${r.avg_pos}</div></div>
        <div class="col-num muted" style="font-size:11px">FL@${r.fl_lap_pct||'-'}%</div>
        <div class="col-num accent">${r.finish_rate}%</div>
      </div>`;
    });
    html += `</div>`;
  }
  html += `</div>`;

  // 3) 周六 RC1 vs 周日 RC2 + 队友内战
  html += `<div class="cols-2">`;
  if(aw.rc1_vs_rc2 && aw.rc1_vs_rc2.length){
    html += `<div class="card"><div class="card-hd"><h3>🔄 周六 Race 1 vs 周日 Race 2 隔夜反弹榜</h3><span class="meta">周日名次提升幅度</span></div>`;
    aw.rc1_vs_rc2.slice(0, 8).forEach((r, i) => {
      html += `<div class="tbl-row" style="grid-template-columns:28px 1fr 90px 64px" onclick="openRider('${escH(r.id)}')">
        <div class="pos">${i+1}</div>
        <div class="rdr-name">${flag(r.country)} #${r.num||'-'} ${escH(r.name)}</div>
        <div class="col-num muted" style="font-size:11px">P${r.avg_rc1} → P${r.avg_rc2}</div>
        <div class="col-num" style="color:${r.delta>0?'var(--ssp-bright)':'var(--danger)'};font-weight:700">${r.delta>0?'+'+r.delta:r.delta}</div>
      </div>`;
    });
    html += `</div>`;
  }

  if(h2h.length){
    html += `<div class="card"><div class="card-hd"><h3>🤝 队友内战榜 (Teammate H2H)</h3><span class="meta">同队正赛 / Superpole 胜负</span></div>`;
    h2h.slice(0, 8).forEach(t => {
      html += `<div class="tbl-row" style="grid-template-columns:1fr 100px;cursor:default">
        <div style="min-width:0">
          <div style="font-size:11px;color:var(--sec2);margin-bottom:2px">${escH(t.team)} · ${motChip(t.motorcycle)}</div>
          <div style="font-size:12px"><b>${flag(t.r1_country)} ${escH(t.r1_name)}</b> vs <b>${flag(t.r2_country)} ${escH(t.r2_name)}</b></div>
        </div>
        <div style="text-align:right">
          <div style="font-size:13px;font-weight:700;color:var(--accent)">${t.race_1} : ${t.race_2}</div>
          <div style="font-size:10px;color:var(--sec2)">排位 ${t.sp_1}:${t.sp_2}</div>
        </div>
      </div>`;
    });
    html += `</div>`;
  }
  html += `</div>`;
  return html;
}

// ===== 官方规则与解读专页 =====
function viewRules(){
  const d = D();
  const reg = BUNDLE.regulations[String(d.season)] || BUNDLE.regulations['2027'];
  let html = `<div class="page-title"><h2>${escH(reg.title)}</h2><span class="cnt">${escH(d.season)} 赛季</span></div>
    <div class="page-desc">${escH(reg.subtitle)} · 点击左上角年份可在 2026 与 2027 规则间对比切换</div>`;

  html += `<div class="rules-grid">`;
  reg.highlights.forEach(h => {
    html += `<div class="rule-card">
      <span class="r-tag">${escH(h.tag)}</span>
      <h4>${escH(h.title)}</h4>
      <p>${escH(h.desc)}</p>
    </div>`;
  });
  html += `</div>`;

  html += `<div class="card"><div class="card-hd"><h3>⏱️ 周末赛制与发车顺位</h3><span class="meta">WorldSSP 双正赛制 (不同于 WSBK 三赛制)</span></div>`;
  reg.format.forEach((f, i) => {
    html += `<div class="tbl-row" style="grid-template-columns:130px 220px 1fr;cursor:default">
      <div style="color:var(--accent);font-size:12px;font-weight:700">${escH(f.step)}</div>
      <div style="font-weight:600;font-size:13px">${i+1}. ${escH(f.name)}</div>
      <div style="font-size:12px;color:var(--sec)">${escH(f.desc)}</div>
    </div>`;
  });
  html += `</div>`;

  const ptsScale = [25,20,16,13,11,10,9,8,7,6,5,4,3,2,1];
  html += `<div class="card"><div class="card-hd"><h3>🏆 积分分配规则</h3><span class="meta">每场正赛前 15 名完赛得分 · 制造商榜取每场最高名次车手</span></div>
    <div class="pts-scale-bar">`;
  ptsScale.forEach((pt, idx) => {
    html += `<div class="pts-cell"><div class="rk">P${idx+1}</div><div class="pt">${pt}</div></div>`;
  });
  html += `</div></div>`;

  html += `<div class="cols-2">
    <div class="card"><div class="card-hd"><h3>⚙️ Next Generation 多缸排量标准</h3><span class="meta">多构型同场竞技</span></div>`;
  reg.tech_classes.forEach(tc => {
    html += `<div class="tbl-row" style="grid-template-columns:110px 1fr;cursor:default">
      <div><div style="font-weight:700;font-size:12px">${escH(tc.layout)}</div><div style="font-size:11px;color:var(--accent)">${escH(tc.disp)}</div></div>
      <div><div style="font-size:12px;font-weight:600">${escH(tc.models)}</div><div style="font-size:11px;color:var(--sec);margin-top:2px">${escH(tc.note)}</div></div>
    </div>`;
  });
  html += `</div>`;

  html += `<div class="card"><div class="card-hd"><h3>⚖️ BoP 性能平衡与监管要点</h3><span class="meta">${escH(d.season)} 技术红线</span></div>`;
  reg.bop.forEach((b, i) => {
    html += `<div class="tbl-row" style="grid-template-columns:30px 1fr;cursor:default">
      <div class="pos">${i+1}</div>
      <div style="font-size:12px;color:var(--label)">${escH(b)}</div>
    </div>`;
  });
  html += `</div></div>`;
  return html;
}

// ===== 车手抽屉 (含跨赛季对比 & 加入 PK) =====
function ds(v,l,c){ return `<div class="dr-stat"><div class="v ${c||''}">${v}</div><div class="l">${l}</div></div>`; }
function openRider(id){
  const d = D();
  const r = d.riders.find(x => x.id === id);
  if(!r) return;
  const rounds = getRounds(d);

  const cross = BUNDLE.season_order.map(yr => {
    const sr = BUNDLE.seasons[yr].riders.find(x => x.id === id);
    return sr ? { yr, sr } : null;
  }).filter(Boolean);

  let h = `<button class="dr-close" onclick="closeDrawer()">×</button>
    <div class="dr-header">
      <div class="nb">#${r.num||'-'} · ${escH(d.season)} WorldSSP</div>
      <div class="nm">${flag(r.country)} ${escH(r.name)}</div>
      <div class="ct">${escH(r.country||'')}${r.team?' · '+escH(r.team):''}${r.motorcycle?' · '+motChip(r.motorcycle):''}</div>
      <div style="margin-top:10px"><button class="f-chip active" onclick="startPkWith('${escH(r.id)}')">⚔️ 与其他车手 PK 对比</button></div>
    </div>
    <div class="dr-stats">
      ${ds(r.points, '官方积分', 'accent')}
      ${ds(r.wins, '分站胜场', 'gold')}
      ${ds(r.podiums, '领奖台')}
      ${ds(r.poles||0, 'Superpole杆位')}
      ${ds(r.fl, '最快圈')}
      ${ds(r.max_speed?r.max_speed:'—', '最高极速km/h')}
      ${ds(r.avg_pos||'—', '平均完赛')}
      ${ds(r.dnf, '未完赛')}
    </div>`;

  if(cross.length > 1){
    h += `<div class="dr-section-t">跨赛季战绩对比</div><div class="pr-grid">`;
    cross.forEach(({yr, sr}) => {
      h += `<div class="pr-row" style="grid-template-columns:1fr auto">
        <div><div class="rnd">${escH(yr)} 赛季</div><div class="rc">${sr.wins}胜 · ${sr.podiums}台 · ${escH(sr.motorcycle||'')}</div></div>
        <div class="pp" style="color:var(--accent)">${sr.points} PTS</div>
      </div>`;
    });
    h += `</div>`;
  }

  h += `<div class="dr-section-t">各分站表现</div><div class="pr-grid">`;
  rounds.forEach(rd => {
    ['RC1','RC2'].forEach(rt => {
      const rk = rd.k + '_' + rt;
      const pr = r.per_race[rk];
      if(!pr) return;
      const race = d.races.find(x => x.rk === rk);
      const p = pr.pos;
      const pk = p===1?'p1':p===2?'p2':p===3?'p3':(pr.status!=='Classified'&&p>20?'dnf':'');
      const posTxt = (pr.status!=='Classified'&&p>20) ? escH((pr.status||'DNF').substr(0,3).toUpperCase()) : p;
      const myFl = race && race.results.find(x => x.id === id);
      const isFl = myFl && myFl.fl_pos === 1;
      h += `<div class="pr-row">
        <div><div class="rnd">${flag(rd.country)} ${escH(rd.k)}</div><div class="rc">${RACE_LABELS[rt]} · ${pr.grid?'P'+pr.grid+'发车':'—'}</div></div>
        <div class="pp ${pk}">${posTxt}</div>
        <div class="ft ${isFl?'best':''}">${myFl&&myFl.fl_ms?fmtLap(myFl.fl_ms):'—'}</div>
      </div>`;
    });
  });
  h += `</div>`;
  document.getElementById('drawerPanel').innerHTML = h;
  document.getElementById('drawer').classList.add('open');
}

// ===== 厂商专栏 =====
function renderMfrProgressionSVG(d, mfrs){
  const top5 = mfrs.slice(0, 5);
  if(!top5.length || !(d.round_order||[]).length) return '';
  const rounds = d.round_order;
  const W = 720, H = 210, padL = 42, padR = 20, padT = 18, padB = 28;
  const seriesList = top5.map(m => {
    let cum = 0;
    const pts = (m.round_pts || []).map(v => (cum += v));
    return { name: m.name, pts };
  });
  const maxY = Math.max(...seriesList.flatMap(s => s.pts), 25);
  const stepX = rounds.length > 1 ? (W - padL - padR) / (rounds.length - 1) : 1;
  const yAt = v => padT + (H - padT - padB) * (1 - v / maxY);

  let grid = '';
  for(let k = 0; k <= 4; k++){
    const val = Math.round((maxY / 4) * k);
    const y = yAt(val);
    grid += `<line x1="${padL}" y1="${y}" x2="${W-padR}" y2="${y}" stroke="rgba(255,255,255,0.08)" stroke-dasharray="3,3"/>
      <text x="${padL-6}" y="${y+3}" fill="#63636a" font-size="10" text-anchor="end">${val}</text>`;
  }
  rounds.forEach((rd, idx) => {
    grid += `<text x="${padL + idx * stepX}" y="${H-8}" fill="#98989f" font-size="10" text-anchor="middle">${escH(rd)}</text>`;
  });

  let paths = '', leg = '';
  seriesList.forEach((s, idx) => {
    const col = CHART_COLORS[idx % CHART_COLORS.length];
    const pts = s.pts.map((v, i) => `${(padL + i * stepX).toFixed(1)},${yAt(v).toFixed(1)}`).join(' ');
    paths += `<polyline class="svg-line" pathLength="100" fill="none" stroke="${col}" stroke-width="2.4" style="animation-delay:${idx*90}ms" points="${pts}"/>`;
    s.pts.forEach((v, i) => {
      paths += `<circle cx="${(padL + i * stepX).toFixed(1)}" cy="${yAt(v).toFixed(1)}" r="3" fill="${col}"><title>${escH(s.name)} · ${escH(rounds[i])}: ${v} pts</title></circle>`;
    });
    leg += `<span><i style="background:${col}"></i>${escH(s.name)} (${escH(CN_MFR[s.name]||'')})</span>`;
  });

  return `<div class="card"><div class="card-hd"><h3>📈 TOP 5 制造商积分走势</h3><span class="meta">按每场该品牌最佳完赛车手积分累计</span></div>
    <div class="svg-chart-wrap">
      <svg viewBox="0 0 ${W} ${H}" style="width:100%;max-width:900px;height:auto;display:block">${grid}${paths}</svg>
      <div class="svg-legend">${leg}</div>
    </div></div>`;
}

function viewManufacturers(){
  const d = D();
  const mfrs = d.mfr_matrix || [];
  let html = `<div class="page-title"><h2>${d.season} 厂商专栏</h2><span class="cnt">${mfrs.length} 家制造商</span></div>
    <div class="page-desc">官方制造商积分、参赛车型矩阵、极速峰值、合作车队与核心车手贡献</div>`;
  if(!mfrs.length){
    return html + `<div class="empty-note">${d.season} 赛季尚未开赛，厂商性能与积分数据将在首站后更新</div>`;
  }

  const topMfr = mfrs[0];
  const spdMfr = [...mfrs].sort((a,b) => (b.max_speed||0) - (a.max_speed||0))[0];
  const relMfr = [...mfrs].filter(m => m.starts >= 10).sort((a,b) => a.dnf_rate - b.dnf_rate)[0] || topMfr;

  html += `<div class="hero-grid">
    <div class="hero-card lead">
      <div class="crown">🏭</div>
      <div style="flex:1;min-width:0"><div class="ti gold">领跑制造商</div>
        <div class="nm">${escH(topMfr.name)} <span style="font-size:13px;color:var(--sec)">${escH(CN_MFR[topMfr.name]||'')}</span></div>
        <div class="mt">${motChip((topMfr.models&&topMfr.models[0])||topMfr.name)} · ${topMfr.wins}胜 · ${topMfr.podiums}领奖台 · ${topMfr.poles}杆位</div></div>
      <div style="text-align:right"><div style="font-size:30px;font-weight:800;color:var(--accent)" data-count="${topMfr.points}">${topMfr.points}</div><div style="font-size:11px;color:var(--sec)">PTS</div></div>
    </div>
    <div class="hero-card">
      <div class="ti blue">🚀 最快极速厂商</div>
      <div class="nm" style="font-size:14px;margin-top:6px">${escH(spdMfr.name)} ${escH(CN_MFR[spdMfr.name]||'')}</div>
      <div class="mt">${motChip((spdMfr.models&&spdMfr.models[0])||spdMfr.name)}</div>
      <div class="mt">${spdMfr.max_speed||'—'} km/h</div>
    </div>
    <div class="hero-card">
      <div class="ti green">🎯 最稳可靠厂商</div>
      <div class="nm" style="font-size:14px;margin-top:6px">${escH(relMfr.name)} ${escH(CN_MFR[relMfr.name]||'')}</div>
      <div class="mt">${motChip((relMfr.models&&relMfr.models[0])||relMfr.name)}</div>
      <div class="mt">退赛率 ${relMfr.dnf_rate}% (${relMfr.starts}场次)</div>
    </div>
  </div>`;

  html += renderMfrProgressionSVG(d, mfrs);

  html += `<div class="round-cards-grid">`;
  mfrs.forEach((m, idx) => {
    const rank = m.pos || (idx + 1);
    const pk = rank <= 3 ? ('p' + rank) : '';
    const ridersHtml = (m.top_riders || []).slice(0, 4).map(r =>
      `<span class="f-chip" onclick="event.stopPropagation();openRider('${escH(r.id)}')">${flag(r.country)} #${r.num||'-'} ${escH(r.name)} (${r.points})</span>`
    ).join('');
    html += `<div class="round-card" onclick="openManufacturer('${escH(m.name)}')">
      <div class="rc-top">
        <div style="min-width:0">
          <div class="rc-title"><span class="pos ${pk}" style="margin-right:6px">#${rank}</span>${motChip(m.name)} <span style="font-size:12px;color:var(--sec)">${escH(CN_MFR[m.name]||'')}</span></div>
          <div class="rc-sub">${escH((m.models||[]).join(' / ')||m.name)} · ${m.teams_count} 支车队 · ${m.riders_count} 位车手</div>
        </div>
        <div style="text-align:right;font-weight:800;font-size:18px;color:var(--accent)">${m.points}<div style="font-size:9px;color:var(--sec2);font-weight:600">PTS</div></div>
      </div>
      <div class="sc-metrics" style="margin-bottom:0;flex-wrap:wrap">
        <span>胜场 <b>${m.wins}</b></span>
        <span>领奖台 <b>${m.podiums}</b></span>
        <span>杆位 <b>${m.poles}</b></span>
        <span>极速 <b>${m.max_speed||'—'}</b></span>
        <span>均完赛 <b>${m.avg_pos?'P'+m.avg_pos:'—'}</b></span>
        <span>退赛率 <b>${m.dnf_rate}%</b></span>
      </div>
      <div style="display:flex;flex-wrap:wrap;gap:5px;padding-top:8px;border-top:1px dashed var(--sep)">${ridersHtml}</div>
    </div>`;
  });
  html += `</div>`;
  return html;
}

function openManufacturer(brandName){
  const d = D();
  const m = (d.mfr_matrix || []).find(x => x.name === brandName);
  if(!m) return;
  const rank = m.pos || ((d.mfr_matrix || []).indexOf(m) + 1);
  let h = `<button class="dr-close" onclick="closeDrawer()">×</button>
    <div class="dr-header">
      <div class="nb">第 #${rank} 名制造商 · ${escH(d.season)} WorldSSP</div>
      <div class="nm">🏭 ${escH(m.name)} ${escH(CN_MFR[m.name]||'')}</div>
      <div class="ct">${escH((m.models||[]).join(' / '))} · ${m.teams_count} 支车队 · ${m.riders_count} 位车手</div>
    </div>
    <div class="dr-stats">
      ${ds(m.points, '官方积分', 'accent')}
      ${ds(m.wins, '分站胜场', 'gold')}
      ${ds(m.podiums, '领奖台')}
      ${ds(m.poles, 'Superpole杆位')}
      ${ds(m.fl||0, '最快圈')}
      ${ds(m.max_speed||'—', '最高极速km/h')}
      ${ds(m.avg_pos?('P'+m.avg_pos):'—', '平均完赛')}
      ${ds(m.dnf_rate+'%', '退赛率')}
    </div>
    <div class="dr-section-t">合作车队 (${m.teams_count})</div>
    <div class="pr-grid">`;
  (m.teams || []).forEach(tm => {
    h += `<div class="pr-row" style="grid-template-columns:1fr auto;cursor:pointer" onclick="openTeam('${escH(tm)}')">
      <div class="rnd">🛡️ ${escH(tm)}</div>
      <div style="font-size:11px;color:var(--accent)">查看 →</div>
    </div>`;
  });
  h += `</div><div class="dr-section-t">核心车手贡献</div><div class="pr-grid">`;
  (m.top_riders || []).forEach(r => {
    h += `<div class="pr-row" style="grid-template-columns:1fr auto;cursor:pointer" onclick="openRider('${escH(r.id)}')">
      <div><div class="rnd">${flag(r.country)} #${r.num||'-'} ${escH(r.name)}</div><div class="rc">${r.wins}胜 · ${r.podiums}台</div></div>
      <div class="pp" style="color:var(--accent)">${r.points} PTS</div>
    </div>`;
  });
  h += `</div><div class="dr-section-t">分站制造商积分</div><div class="pr-grid">`;
  (d.round_order || []).forEach((rd, idx) => {
    const pts = (m.round_pts && m.round_pts[idx]) || 0;
    const rInfo = d.rounds[rd] || {};
    h += `<div class="pr-row" style="grid-template-columns:1fr auto">
      <div><div class="rnd">${flag(rInfo.country)} ${escH(rd)}</div><div class="rc">${escH(rInfo.date||'')}</div></div>
      <div class="pp" style="color:${pts>0?'var(--accent)':'var(--sec2)'}">+${pts}</div>
    </div>`;
  });
  h += `</div>`;
  document.getElementById('drawerPanel').innerHTML = h;
  document.getElementById('drawer').classList.add('open');
}
function closeDrawer(){ document.getElementById('drawer').classList.remove('open'); }

// ===== Cmd/Ctrl+K 快捷面板 =====
function openCmdK(){
  document.getElementById('cmdkModal').classList.add('open');
  const inp = document.getElementById('cmdkInput');
  inp.value = '';
  renderCmdKList('');
  setTimeout(() => inp.focus(), 20);
}
function closeCmdK(){ document.getElementById('cmdkModal').classList.remove('open'); }
function renderCmdKList(q){
  const s = q.trim().toLowerCase();
  const d = D();
  const items = [];
  BUNDLE.season_order.forEach(yr => {
    if(!s || yr.includes(s)) items.push({ lbl:`切换到 ${yr} 赛季`, ty:'赛季', fn:`closeCmdK();selectSeason('${yr}')` });
  });
  if(!s || '规则'.includes(s) || 'rules'.includes(s) || 'bop'.includes(s)){
    items.push({ lbl:`查看 ${d.season} 官方规则与解读`, ty:'规则', fn:`closeCmdK();setView('rules')` });
  }
  if(!s || '分析'.includes(s) || 'pk'.includes(s) || '超车'.includes(s)){
    items.push({ lbl:`查看 ${d.season} 深度分析与专项榜单`, ty:'分析', fn:`closeCmdK();setView('analytics')` });
  }
  getRounds(d).forEach(rd => {
    if(!s || rd.k.toLowerCase().includes(s) || rd.name.toLowerCase().includes(s)){
      items.push({ lbl:`${flag(rd.country)} ${rd.k} · ${rd.name}`, ty:'分站', fn:`closeCmdK();goRound('${rd.k}')` });
    }
  });
  d.riders.forEach(r => {
    if(!s || r.name.toLowerCase().includes(s) || String(r.num||'').includes(s)){
      items.push({ lbl:`${flag(r.country)} #${r.num||'-'} ${r.name} (${r.points} pts)`, ty:'车手', fn:`closeCmdK();openRider('${escH(r.id)}')` });
    }
  });
  (d.teams || []).forEach(t => {
    if(!s || t.name.toLowerCase().includes(s)){
      items.push({ lbl:`🛡️ ${t.name} (${t.points} pts)`, ty:'车队', fn:`closeCmdK();openTeam('${escH(t.name)}')` });
    }
  });
  (d.mfr_matrix || []).forEach(m => {
    const cn = CN_MFR[m.name] || '';
    if(!s || m.name.toLowerCase().includes(s) || cn.includes(s)){
      items.push({ lbl:`🏭 ${m.name} ${cn} (${m.points} pts)`, ty:'厂商', fn:`closeCmdK();openManufacturer('${escH(m.name)}')` });
    }
  });
  document.getElementById('cmdkList').innerHTML = items.slice(0, 16).map(it =>
    `<div class="cmdk-item" onclick="${it.fn}"><span>${escH(it.lbl)}</span><span class="ty">${it.ty}</span></div>`
  ).join('') || `<div class="cmdk-item" style="color:var(--sec)">无匹配结果</div>`;
}

function setView(v){ curView = v; toggleSidebar(false); render(); scrollToTop(); }
function setRound(k){
  const d = D();
  curRound = k;
  const rcs = getRacesByRound(d)[k] || [];
  if(!rcs.find(r => r.race === curRaceTab)) curRaceTab = rcs[0]?.race || 'RC1';
}
function setRaceTab(rt){ curRaceTab = rt; render(); }
function goRace(k){ setRound(k); setView('races'); }
function goRound(k){ curRound = k; toggleSidebar(false); setView('roundDetail'); }

document.querySelectorAll('.nav-item').forEach(n => { n.onclick = () => setView(n.dataset.view); });
document.addEventListener('keydown', e => {
  if((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === 'k'){ e.preventDefault(); openCmdK(); }
  else if(e.key === 'Escape'){ closeDrawer(); closeCmdK(); }
  else if((e.key === 'ArrowLeft' || e.key === 'ArrowRight') && (curView==='races' || curView==='roundDetail') && !document.getElementById('cmdkModal').classList.contains('open')){
    const order = D().round_order || [];
    const idx = order.indexOf(curRound);
    if(idx >= 0){
      const next = e.key === 'ArrowRight' ? order[idx+1] : order[idx-1];
      if(next){ setRound(next); render(); }
    }
  }
});
document.getElementById('mainScroll').addEventListener('scroll', e => {
  document.getElementById('backTop').classList.toggle('show', e.target.scrollTop > 300);
});
document.getElementById('mainScroll').addEventListener('mousemove', e => {
  const card = e.target.closest ? e.target.closest('.spot-card') : null;
  if(!card) return;
  const r = card.getBoundingClientRect();
  card.style.setProperty('--mx', (e.clientX - r.left) + 'px');
  card.style.setProperty('--my', (e.clientY - r.top) + 'px');
});
window.addEventListener('hashchange', () => { applyHash(); render(); });

applyHash();
render();
</script>
</body>
</html>
"""

final_html = (
    HTML
    .replace("__SEASON__", str(ACTIVE_SEASON))
    .replace("__BUNDLE__", BUNDLE_JSON)
    .replace("__FLAGS__", json.dumps(FLAGS, ensure_ascii=False))
)

out_path = os.path.join(HERE, "index.html")
with open(out_path, "w", encoding="utf-8") as f:
    f.write(final_html)

print(f"✅ 已生成 {out_path}")
print(f"   文件大小: {os.path.getsize(out_path)//1024} KB")
print(f"   包含赛季: {', '.join(SEASON_ORDER)} (默认 {ACTIVE_SEASON})")
for yr in SEASON_ORDER:
    sp = SEASONS_PAYLOAD[yr]
    print(f"   - {yr}: {sp['total_rounds_done']}/{sp['total_rounds']} 分站, {sp['total_races']} 场比赛, {sp['total_riders']} 位车手")
