# 香港每日出入境旅客流量分析

**Hong Kong Daily Cross-Border Passenger Traffic Analysis**

用 pandas + matplotlib 分析香港 17 个出入境管制站 2021–2026 年的每日旅客流量，量化疫情封关后的客流复苏，并刻画节假日与政策事件对通关量的冲击。

---

## 项目亮点

- **疫情复苏的完整叙事**：2021 年封关期年客流仅约 190 万，2023 年全面复常后飙升至约 2.1 亿，**一年间增长约 40 倍**。
- **多维汇总**：按年 / 月 / 管制站 / 出入境方向生成 6 张汇总表，覆盖三类旅客（香港居民、内地访客、其他访客）。
- **可视化叙事**：4 张图展示月度趋势、口岸排名、旅客结构与节假日 / 政策节点标注。
- **可复现**：两条脚本一键从原始 CSV 重跑全部结果，环境依赖仅 pandas + matplotlib。

## 核心结论

| 指标 | 结果 |
| --- | --- |
| 累计旅客总量（2021–2026） | 约 **11.9 亿** 人次 |
| 2023 年同比 2022 年 | 约 **40.2 倍** |
| 单日峰值 | 2026-11-28，约 **136 万** 人次 |
| 最繁忙口岸 | 罗湖（约 2.5 亿） |
| 旅客构成 | 香港居民 69.7% · 内地访客 23.3% · 其他访客 7.0% |

## 图表展示

### 月度趋势
![月度趋势](outputs/figures/月度趋势.png)

### 口岸排名
![口岸排名](outputs/figures/口岸排名.png)

### 旅客结构
![旅客结构](outputs/figures/旅客结构.png)

### 节假日与政策节点
![节假日与政策节点](outputs/figures/节假日与政策节点.png)

## 数据说明

`data/statistics_on_daily_passenger_traffic.csv` 为香港各出入境管制站每日旅客流量的公开统计数据，覆盖 2021-01-01 至 2026 年（2026-12 为月初部分数据）。字段如下：

| 字段 | 说明 |
| --- | --- |
| 日期 | 格式 `DD-MM-YYYY` |
| 管制站 | 出入境口岸（罗湖、机场、高铁西九龙等 17 个） |
| 入境 / 出境 | 出入境方向 |
| 香港居民 / 内地访客 / 其他访客 | 三类旅客人数 |
| 总计 | 当日该口岸该方向旅客总数 |

> 数据来源：香港政府公开的出入境旅客统计数据（香港入境事务处）。
> 完整分析流程见 [analysis.ipynb](analysis.ipynb)。

## 通关阶段划分

| 阶段 | 时间 | 说明 |
| --- | --- | --- |
| 封关期 | 2021-01-01 ~ 2023-01-07 | 疫情封关，客流极少 |
| 首阶段通关 | 2023-01-08 ~ 2023-02-05 | 第一阶段恢复通关 |
| 全面复常期 | 2023-02-06 起 | 全面恢复正常通关 |

## 项目结构

```
.
├── README.md
├── requirements.txt
├── data/
│   └── statistics_on_daily_passenger_traffic.csv   # 原始数据
├── scripts/
│   ├── 01_clean_and_metrics.py        # 清洗 + 基础指标 → outputs/tables/
│   └── 02_event_holiday_analysis.py   # 节假日/政策事件分析 → outputs/figures/
└── outputs/
    ├── figures/    # 4 张图表
    └── tables/     # 6 张汇总表
```

## 快速开始

```bash
pip install -r requirements.txt

python scripts/01_clean_and_metrics.py        # 生成汇总表
python scripts/02_event_holiday_analysis.py   # 生成图表
```

> 图表脚本使用中文字体，Windows 下依赖「微软雅黑 / 黑体 / 宋体」（脚本已内置字体回退）；其他系统请安装相应中文字体。

## 技术栈

- Python 3.13
- pandas（数据清洗与聚合）
- matplotlib（可视化）

## License

[MIT](LICENSE)
