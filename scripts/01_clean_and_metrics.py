# -*- coding: utf-8 -*-
"""
01_clean_and_metrics.py
香港每日出入境旅客流量 —— 数据清洗与基础指标统计

做了什么：
1. 读取原始 CSV（data/statistics_on_daily_passenger_traffic.csv），解析日期，
   新增「年 / 月 / 阶段」等字段。
2. 生成汇总表到 outputs/tables/：
   - 汇总_按年.csv                按年度合计
   - 汇总_按月合计.csv             按月度合计
   - 汇总_按管制站.csv             按管制站合计（总量降序）
   - 汇总_按管制站_按方向.csv       按管制站 × 出入境方向
   - 汇总_按月_按方向.csv           按月度 × 出入境方向
   - 汇总_管制站_阶段恢复情况.csv    各口岸三个阶段总量、恢复倍数与占比
3. 在控制台打印各口岸三个阶段总量与恢复倍数。

运行：python scripts/01_clean_and_metrics.py
"""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "statistics_on_daily_passenger_traffic.csv"
TABLES = ROOT / "outputs" / "tables"
TABLES.mkdir(parents=True, exist_ok=True)

PASSENGER_COLS = ["香港居民", "内地访客", "其他访客", "总计"]


def load() -> pd.DataFrame:
    """读取并清洗原始数据。"""
    df = pd.read_csv(DATA, encoding="utf-8-sig")
    df["日期"] = pd.to_datetime(df["日期"], format="%d-%m-%Y")
    df["年"] = df["日期"].dt.year
    df["月"] = df["日期"].dt.strftime("%Y-%m")

    # 通关阶段：封关期 / 首阶段通关（2023-01-08 起）/ 全面复常期（2023-02-06 起）
    def period(d):
        if d < pd.Timestamp("2023-01-08"):
            return "封关期"
        if d < pd.Timestamp("2023-02-06"):
            return "首阶段通关"
        return "全面复常期"

    df["阶段"] = df["日期"].apply(period)
    return df


def save(df: pd.DataFrame, name: str) -> None:
    df.to_csv(TABLES / name, index=False, encoding="utf-8-sig")
    print(f"已保存 {name}")


def main() -> None:
    df = load()

    # 1) 按年度
    save(df.groupby("年")[PASSENGER_COLS].sum().reset_index(), "汇总_按年.csv")

    # 2) 按月度合计
    save(
        df.groupby(["年", "月"])[PASSENGER_COLS].sum().reset_index(),
        "汇总_按月合计.csv",
    )

    # 3) 按管制站（总量降序）
    save(
        df.groupby("管制站")[PASSENGER_COLS]
        .sum()
        .sort_values("总计", ascending=False)
        .reset_index(),
        "汇总_按管制站.csv",
    )

    # 4) 按管制站 × 方向
    save(
        df.groupby(["管制站", "入境 / 出境"])[PASSENGER_COLS].sum().reset_index(),
        "汇总_按管制站_按方向.csv",
    )

    # 5) 按月 × 方向
    save(
        df.groupby(["年", "月", "入境 / 出境"])[PASSENGER_COLS].sum().reset_index(),
        "汇总_按月_按方向.csv",
    )

    # 6) 各口岸三个阶段总量 + 恢复倍数 + 复常期占比
    stage = df.groupby(["管制站", "阶段"])["总计"].sum().unstack(fill_value=0)
    denom = stage["封关期"].astype(float).replace(0, float("nan"))
    stage["恢复倍数"] = (stage["全面复常期"] / denom).round(1)
    total = stage["全面复常期"].sum()
    stage["复常期占比%"] = (stage["全面复常期"] / total * 100).round(1)
    stage = stage.sort_values("全面复常期", ascending=False)
    stage = stage[["封关期", "首阶段通关", "全面复常期", "恢复倍数", "复常期占比%"]]
    save(stage.reset_index(), "汇总_管制站_阶段恢复情况.csv")

    print("\n各口岸三个阶段总量与恢复倍数（按全面复常期降序）：")
    print(stage.to_string())


if __name__ == "__main__":
    main()
