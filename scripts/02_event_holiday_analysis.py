# -*- coding: utf-8 -*-
"""
02_event_holiday_analysis.py
香港每日出入境旅客流量 —— 节假日与政策事件分析

生成 outputs/figures/ 下的四张图：
1. 月度趋势.png         —— 出入境旅客总量月度趋势（含通关阶段背景）
2. 口岸排名.png         —— 各管制站累计旅客总量排名
3. 旅客结构.png         —— 旅客构成（香港居民 / 内地访客 / 其他访客）堆叠面积
4. 节假日与政策节点.png  —— 每日总量走势 + 节假日 / 政策事件标注

运行：python scripts/02_event_holiday_analysis.py
可选：FIGURES_DIR=/path/to/dir 覆盖图片输出目录。
"""
import os
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "statistics_on_daily_passenger_traffic.csv"
FIGURES = Path(os.environ.get("FIGURES_DIR", ROOT / "outputs" / "figures"))
FIGURES.mkdir(parents=True, exist_ok=True)

plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "SimSun"]
plt.rcParams["axes.unicode_minus"] = False

PASSENGER_COLS = ["香港居民", "内地访客", "其他访客"]

# 政策节点（口岸通关阶段切换）
POLICY_EVENTS = {
    "2023-01-08": "首阶段通关",
    "2023-02-06": "全面复常",
}

# 主要节假日起始日（春节为农历正月初一，按各年实际日期标注）
HOLIDAYS = {
    "2021-02-12": "春节",
    "2021-05-01": "五一",
    "2021-10-01": "国庆",
    "2022-02-01": "春节",
    "2022-05-01": "五一",
    "2022-10-01": "国庆",
    "2023-01-22": "春节",
    "2023-05-01": "五一",
    "2023-10-01": "国庆",
    "2024-02-10": "春节",
    "2024-05-01": "五一",
    "2024-10-01": "国庆",
    "2025-01-29": "春节",
    "2025-05-01": "五一",
    "2025-10-01": "国庆",
    "2026-02-17": "春节",
    "2026-05-01": "五一",
    "2026-10-01": "国庆",
}


def load() -> pd.DataFrame:
    df = pd.read_csv(DATA, encoding="utf-8-sig")
    df["日期"] = pd.to_datetime(df["日期"], format="%d-%m-%Y")
    return df


def fig_monthly_trend(df: pd.DataFrame) -> None:
    monthly = df.groupby(df["日期"].dt.to_period("M"))["总计"].sum()
    x = monthly.index.to_timestamp()

    fig, ax = plt.subplots(figsize=(12, 5))
    ax.plot(x, monthly.values, color="#1f77b4", lw=2)

    # 通关阶段背景
    ax.axvspan(x.min(), pd.Timestamp("2023-01-08"), color="#f0f0f0", alpha=0.6)
    ax.axvspan(
        pd.Timestamp("2023-01-08"), pd.Timestamp("2023-02-06"), color="#fff3cd", alpha=0.7
    )
    ymax = float(monthly.max())
    ax.text(pd.Timestamp("2022-03-01"), ymax * 0.92, "封关期", ha="center", color="#999")
    ax.text(pd.Timestamp("2023-01-22"), ymax * 0.92, "首阶段", ha="center", color="#b08d00")
    ax.text(pd.Timestamp("2024-10-01"), ymax * 0.92, "全面复常期", ha="center", color="#666")

    ax.set_title("香港出入境旅客总量月度趋势（2021–2026）")
    ax.set_ylabel("旅客总量（人次）")
    ax.grid(alpha=0.3)
    ax.xaxis.set_major_locator(mdates.YearLocator())
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
    fig.tight_layout()
    fig.savefig(FIGURES / "月度趋势.png", dpi=150)
    plt.close(fig)
    print("已生成 月度趋势.png")


def fig_station_rank(df: pd.DataFrame) -> None:
    s = df.groupby("管制站")["总计"].sum().sort_values()

    fig, ax = plt.subplots(figsize=(10, 8))
    ax.barh(s.index, s.values, color="#4c72b0")
    for i, v in enumerate(s.values):
        ax.text(v, i, f" {v / 1e6:.1f}M", va="center", ha="left", fontsize=8)

    ax.set_title("各管制站累计出入境旅客总量排名")
    ax.set_xlabel("旅客总量（人次）")
    ax.grid(axis="x", alpha=0.3)
    fig.tight_layout()
    fig.savefig(FIGURES / "口岸排名.png", dpi=150)
    plt.close(fig)
    print("已生成 口岸排名.png")


def fig_structure(df: pd.DataFrame) -> None:
    monthly = df.groupby(df["日期"].dt.to_period("M"))[PASSENGER_COLS].sum()
    x = monthly.index.to_timestamp()

    fig, ax = plt.subplots(figsize=(12, 5))
    ax.stackplot(
        x,
        monthly["香港居民"],
        monthly["内地访客"],
        monthly["其他访客"],
        labels=["香港居民", "内地访客", "其他访客"],
        colors=["#4c72b0", "#dd8452", "#55a868"],
        alpha=0.85,
    )
    ax.legend(loc="upper left")
    ax.set_title("香港出入境旅客构成（月度，2021–2026）")
    ax.set_ylabel("旅客总量（人次）")
    ax.grid(alpha=0.3)
    ax.xaxis.set_major_locator(mdates.YearLocator())
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
    fig.tight_layout()
    fig.savefig(FIGURES / "旅客结构.png", dpi=150)
    plt.close(fig)
    print("已生成 旅客结构.png")


def fig_events(df: pd.DataFrame) -> None:
    daily = df.groupby("日期")["总计"].sum()
    ymax = float(daily.max())

    fig, ax = plt.subplots(figsize=(14, 5.5))
    ax.plot(daily.index, daily.values, lw=0.8, color="#333", alpha=0.85)

    # 政策事件：红色虚线 + 标签
    for d, label in POLICY_EVENTS.items():
        dt = pd.Timestamp(d)
        ax.axvline(dt, color="#d62728", ls="--", alpha=0.8, lw=1.2)
        ax.text(
            dt, ymax * 0.97, label, rotation=90, va="top", ha="center",
            fontsize=8, color="#d62728",
        )

    # 节假日：浅蓝竖线 + 标签
    for d, label in HOLIDAYS.items():
        dt = pd.Timestamp(d)
        ax.axvline(dt, color="#9ecae1", alpha=0.5, lw=0.6)
        ax.text(
            dt, ymax * 0.86, label, rotation=90, va="top", ha="center",
            fontsize=7, color="#3182bd",
        )

    ax.set_title("香港每日出入境旅客总量与节假日 / 政策节点（2021–2026）")
    ax.set_ylabel("旅客总量（人次）")
    ax.grid(alpha=0.25)
    ax.xaxis.set_major_locator(mdates.YearLocator())
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
    fig.tight_layout()
    fig.savefig(FIGURES / "节假日与政策节点.png", dpi=150)
    plt.close(fig)
    print("已生成 节假日与政策节点.png")


def main() -> None:
    df = load()
    fig_monthly_trend(df)
    fig_station_rank(df)
    fig_structure(df)
    fig_events(df)
    print("\n全部图片已生成到", FIGURES)


if __name__ == "__main__":
    main()
