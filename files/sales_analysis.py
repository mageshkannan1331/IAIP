import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import seaborn as sns
from matplotlib.gridspec import GridSpec

# ── Style ──────────────────────────────────────────────────────────────────
sns.set_theme(style="whitegrid", palette="muted")
COLORS = ["#2E86AB", "#A23B72", "#F18F01", "#C73E1D", "#3B1F2B",
          "#44BBA4", "#E94F37", "#393E41", "#F5A623", "#7B4F6A"]
plt.rcParams.update({
    "font.family": "DejaVu Sans", "axes.titlesize": 13,
    "axes.labelsize": 11, "xtick.labelsize": 9, "ytick.labelsize": 9,
})

import os

# Use project-local paths (Windows + relative execution)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_PATH = os.path.join(BASE_DIR, "sales_data.csv")
OUT = os.path.join(BASE_DIR, "charts") + os.sep
os.makedirs(OUT, exist_ok=True)

df = pd.read_csv(DATA_PATH, parse_dates=["Date"])

# ── KPIs ───────────────────────────────────────────────────────────────────
total_rev   = df["Revenue"].sum()
total_prof  = df["Profit"].sum()
profit_mar  = total_prof / total_rev * 100
total_orders = len(df)
avg_order   = df["Revenue"].mean()

print("=" * 50)
print("  SALES DATA ANALYSIS — FULL REPORT")
print("=" * 50)
print(f"  Total Revenue  : ${total_rev:>12,.0f}")
print(f"  Total Profit   : ${total_prof:>12,.0f}")
print(f"  Profit Margin  : {profit_mar:>11.1f}%")
print(f"  Total Orders   : {total_orders:>12,}")
print(f"  Avg Order Value: ${avg_order:>12,.2f}")
print("=" * 50)


# ══════════════════════════════════════════════════════════════════════════
# CHART 1 — Monthly Revenue Trend (2022-2024)
# ══════════════════════════════════════════════════════════════════════════
monthly = df.groupby(["Year", "Month"])["Revenue"].sum().reset_index()
monthly["Period"] = pd.to_datetime(monthly[["Year","Month"]].assign(day=1))

fig, ax = plt.subplots(figsize=(13, 5))
for yr, grp in monthly.groupby("Year"):
    ax.plot(grp["Period"], grp["Revenue"]/1e3, marker="o", markersize=4,
            linewidth=2, label=str(yr))
ax.set_title("Monthly Revenue Trend by Year", fontweight="bold", pad=12)
ax.set_ylabel("Revenue ($000s)")
ax.set_xlabel("")
ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"${x:,.0f}K"))
ax.legend(title="Year", framealpha=0.8)
ax.fill_between(monthly["Period"], monthly["Revenue"]/1e3, alpha=0.06, color=COLORS[0])
plt.tight_layout()
plt.savefig(OUT + "01_monthly_revenue_trend.png", dpi=150, bbox_inches="tight")
plt.close()

# ══════════════════════════════════════════════════════════════════════════
# CHART 2 — Seasonal Heatmap (Avg Revenue Month × Year)
# ══════════════════════════════════════════════════════════════════════════
pivot = monthly.pivot(index="Month", columns="Year", values="Revenue") / 1e3
month_labels = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"]
pivot.index = month_labels

fig, ax = plt.subplots(figsize=(8, 7))
sns.heatmap(pivot, annot=True, fmt=".0f", cmap="YlOrRd", ax=ax,
            linewidths=0.5, cbar_kws={"label": "Revenue ($000s)"})
ax.set_title("Seasonal Revenue Heatmap (Month × Year)", fontweight="bold", pad=12)
ax.set_xlabel("Year"); ax.set_ylabel("Month")
plt.tight_layout()
plt.savefig(OUT + "02_seasonal_heatmap.png", dpi=150, bbox_inches="tight")
plt.close()

# ══════════════════════════════════════════════════════════════════════════
# CHART 3 — Revenue & Profit by Category
# ══════════════════════════════════════════════════════════════════════════
cat = df.groupby("Category")[["Revenue","Profit"]].sum().sort_values("Revenue", ascending=False)
cat /= 1e3

fig, ax = plt.subplots(figsize=(10, 5))
x = np.arange(len(cat))
w = 0.38
bars1 = ax.bar(x - w/2, cat["Revenue"], w, label="Revenue", color=COLORS[0], alpha=0.9)
bars2 = ax.bar(x + w/2, cat["Profit"],  w, label="Profit",  color=COLORS[2], alpha=0.9)
ax.set_xticks(x); ax.set_xticklabels(cat.index, rotation=15, ha="right")
ax.set_title("Revenue & Profit by Product Category", fontweight="bold", pad=12)
ax.set_ylabel("Amount ($000s)")
ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"${x:,.0f}K"))
ax.legend(framealpha=0.8)
for b in bars1: ax.text(b.get_x()+b.get_width()/2, b.get_height()+5, f"${b.get_height():,.0f}K", ha="center", va="bottom", fontsize=8)
for b in bars2: ax.text(b.get_x()+b.get_width()/2, b.get_height()+5, f"${b.get_height():,.0f}K", ha="center", va="bottom", fontsize=8)
plt.tight_layout()
plt.savefig(OUT + "03_category_revenue_profit.png", dpi=150, bbox_inches="tight")
plt.close()

# ══════════════════════════════════════════════════════════════════════════
# CHART 4 — Top 10 Products by Revenue
# ══════════════════════════════════════════════════════════════════════════
top10 = df.groupby("Product")["Revenue"].sum().nlargest(10) / 1e3

fig, ax = plt.subplots(figsize=(10, 5))
colors_bar = sns.color_palette("muted", 10)
bars = ax.barh(top10.index[::-1], top10.values[::-1], color=colors_bar)
ax.set_title("Top 10 Products by Total Revenue", fontweight="bold", pad=12)
ax.set_xlabel("Revenue ($000s)")
ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"${x:,.0f}K"))
for b in bars:
    ax.text(b.get_width()+2, b.get_y()+b.get_height()/2, f"${b.get_width():,.0f}K", va="center", fontsize=9)
plt.tight_layout()
plt.savefig(OUT + "04_top10_products.png", dpi=150, bbox_inches="tight")
plt.close()

# ══════════════════════════════════════════════════════════════════════════
# CHART 5 — Revenue by Region (Pie + Bar combo)
# ══════════════════════════════════════════════════════════════════════════
region = df.groupby("Region")["Revenue"].sum().sort_values(ascending=False)

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))
wedges, texts, autotexts = ax1.pie(
    region.values, labels=region.index, autopct="%1.1f%%",
    colors=COLORS[:len(region)], startangle=140,
    wedgeprops={"edgecolor": "white", "linewidth": 1.5})
for at in autotexts: at.set_fontsize(9)
ax1.set_title("Revenue Share by Region", fontweight="bold")

region_q = df.groupby(["Region","Quarter"])["Revenue"].sum().unstack() / 1e3
region_q.plot(kind="bar", ax=ax2, colormap="Set2", width=0.7, edgecolor="white")
ax2.set_title("Revenue by Region & Quarter", fontweight="bold")
ax2.set_ylabel("Revenue ($000s)")
ax2.set_xlabel("")
ax2.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"${x:,.0f}K"))
ax2.tick_params(axis="x", rotation=0)
ax2.legend(title="Quarter", fontsize=8, framealpha=0.8)
plt.tight_layout()
plt.savefig(OUT + "05_region_analysis.png", dpi=150, bbox_inches="tight")
plt.close()

# ══════════════════════════════════════════════════════════════════════════
# CHART 6 — Sales Channel Performance
# ══════════════════════════════════════════════════════════════════════════
chan = df.groupby("Channel").agg(
    Revenue=("Revenue","sum"), Orders=("Order_ID","count"),
    Avg_Order=("Revenue","mean"), Profit_Margin=("Profit","sum")
).reset_index()
chan["Profit_Margin"] = chan["Profit_Margin"] / chan["Revenue"] * 100

fig, axes = plt.subplots(1, 3, figsize=(14, 5))
pal = sns.color_palette("Set2", len(chan))

axes[0].bar(chan["Channel"], chan["Revenue"]/1e3, color=pal)
axes[0].set_title("Total Revenue", fontweight="bold")
axes[0].set_ylabel("Revenue ($000s)")
axes[0].yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"${x:,.0f}K"))
axes[0].tick_params(axis="x", rotation=20)

axes[1].bar(chan["Channel"], chan["Avg_Order"], color=pal)
axes[1].set_title("Average Order Value", fontweight="bold")
axes[1].set_ylabel("Avg Order ($)")
axes[1].yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"${x:,.0f}"))
axes[1].tick_params(axis="x", rotation=20)

axes[2].bar(chan["Channel"], chan["Profit_Margin"], color=pal)
axes[2].set_title("Profit Margin %", fontweight="bold")
axes[2].set_ylabel("Margin (%)")
axes[2].yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{x:.1f}%"))
axes[2].tick_params(axis="x", rotation=20)

fig.suptitle("Sales Channel Performance Dashboard", fontweight="bold", fontsize=14, y=1.01)
plt.tight_layout()
plt.savefig(OUT + "06_channel_performance.png", dpi=150, bbox_inches="tight")
plt.close()

# ══════════════════════════════════════════════════════════════════════════
# CHART 7 — YoY Growth Comparison
# ══════════════════════════════════════════════════════════════════════════
yoy = df.groupby(["Year","Month"])["Revenue"].sum().unstack(level=0) / 1e3
yoy.index = month_labels

fig, ax = plt.subplots(figsize=(12, 5))
x = np.arange(12)
w = 0.27
for i, yr in enumerate(yoy.columns):
    ax.bar(x + i*w, yoy[yr], w, label=str(yr), alpha=0.88,
           color=COLORS[i], edgecolor="white")
ax.set_xticks(x + w)
ax.set_xticklabels(month_labels)
ax.set_title("Year-over-Year Monthly Revenue Comparison", fontweight="bold", pad=12)
ax.set_ylabel("Revenue ($000s)")
ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"${x:,.0f}K"))
ax.legend(title="Year", framealpha=0.8)
plt.tight_layout()
plt.savefig(OUT + "07_yoy_comparison.png", dpi=150, bbox_inches="tight")
plt.close()

# ══════════════════════════════════════════════════════════════════════════
# CHART 8 — Profit Margin by Category (Box Plot)
# ══════════════════════════════════════════════════════════════════════════
df["Profit_Margin_Pct"] = df["Profit"] / df["Revenue"] * 100

fig, ax = plt.subplots(figsize=(11, 5))
order = df.groupby("Category")["Profit_Margin_Pct"].median().sort_values(ascending=False).index
sns.boxplot(data=df, x="Category", y="Profit_Margin_Pct", order=order,
            hue="Category", legend=False, palette="Set3", 
            ax=ax, linewidth=1.2, fliersize=2)
ax.set_title("Profit Margin Distribution by Category", fontweight="bold", pad=12)
ax.set_ylabel("Profit Margin (%)")
ax.set_xlabel("")
ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{x:.0f}%"))
ax.axhline(df["Profit_Margin_Pct"].median(), color="red", linestyle="--", linewidth=1, label="Overall Median")
ax.legend(framealpha=0.8)
plt.tight_layout()
plt.savefig(OUT + "08_profit_margin_boxplot.png", dpi=150, bbox_inches="tight")
plt.close()

# ══════════════════════════════════════════════════════════════════════════
# CHART 9 — Discount Impact on Revenue
# ══════════════════════════════════════════════════════════════════════════
disc = df.groupby("Discount_Pct").agg(
    Avg_Revenue=("Revenue","mean"),
    Orders=("Order_ID","count"),
    Avg_Margin=("Profit_Margin_Pct","mean")
).reset_index()

fig, ax1 = plt.subplots(figsize=(10, 5))
ax2 = ax1.twinx()
ax1.bar(disc["Discount_Pct"].astype(str)+"%" , disc["Avg_Revenue"], color=COLORS[0], alpha=0.8, label="Avg Revenue")
ax2.plot(range(len(disc)), disc["Avg_Margin"], "o-", color=COLORS[2], linewidth=2, markersize=7, label="Avg Margin %")
ax1.set_title("Discount Level vs. Revenue & Profit Margin", fontweight="bold", pad=12)
ax1.set_xlabel("Discount Level")
ax1.set_ylabel("Average Revenue ($)", color=COLORS[0])
ax2.set_ylabel("Average Profit Margin (%)", color=COLORS[2])
ax1.set_xticks(range(len(disc)))
ax1.set_xticklabels([f"{d}%" for d in disc["Discount_Pct"]])
lines1, labels1 = ax1.get_legend_handles_labels()
lines2, labels2 = ax2.get_legend_handles_labels()
ax1.legend(lines1+lines2, labels1+labels2, framealpha=0.8)
plt.tight_layout()
plt.savefig(OUT + "09_discount_impact.png", dpi=150, bbox_inches="tight")
plt.close()

# ══════════════════════════════════════════════════════════════════════════
# CHART 10 — Rolling 30-day Revenue (Moving Average Trend)
# ══════════════════════════════════════════════════════════════════════════
daily = df.groupby("Date")["Revenue"].sum().reset_index()
daily["MA_30"] = daily["Revenue"].rolling(30).mean()
daily["MA_7"]  = daily["Revenue"].rolling(7).mean()

fig, ax = plt.subplots(figsize=(13, 5))
ax.fill_between(daily["Date"], daily["Revenue"]/1e3, alpha=0.15, color=COLORS[0])
ax.plot(daily["Date"], daily["Revenue"]/1e3, color=COLORS[0], linewidth=0.5, alpha=0.5, label="Daily")
ax.plot(daily["Date"], daily["MA_7"]/1e3,  color=COLORS[2], linewidth=1.5, label="7-Day MA")
ax.plot(daily["Date"], daily["MA_30"]/1e3, color=COLORS[3], linewidth=2.2, label="30-Day MA")
ax.set_title("Daily Revenue with Moving Averages", fontweight="bold", pad=12)
ax.set_ylabel("Revenue ($000s)")
ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"${x:,.0f}K"))
ax.legend(framealpha=0.8)
plt.tight_layout()
plt.savefig(OUT + "10_moving_average_trend.png", dpi=150, bbox_inches="tight")
plt.close()

print("\nAll 10 charts saved successfully.")


# ══════════════════════════════════════════════════════════════════════════
# SUMMARY STATS for Excel
# ══════════════════════════════════════════════════════════════════════════
summary = {
    "KPI": ["Total Revenue", "Total Profit", "Overall Profit Margin",
            "Total Orders", "Average Order Value", "Best Month (Revenue)",
            "Best Category (Revenue)", "Best Region (Revenue)",
            "Best Channel (Revenue)", "Best Product (Revenue)"],
    "Value": [
        f"${total_rev:,.0f}",
        f"${total_prof:,.0f}",
        f"{profit_mar:.1f}%",
        f"{total_orders:,}",
        f"${avg_order:,.2f}",
        monthly.loc[monthly['Revenue'].idxmax(), 'Period'].strftime('%b %Y'),
        df.groupby('Category')['Revenue'].sum().idxmax(),
        df.groupby('Region')['Revenue'].sum().idxmax(),
        df.groupby('Channel')['Revenue'].sum().idxmax(),
        df.groupby('Product')['Revenue'].sum().idxmax(),
    ]
}

df_summary = pd.DataFrame(summary)
df_cat = df.groupby("Category").agg(Revenue=("Revenue","sum"), Profit=("Profit","sum"), Orders=("Order_ID","count")).reset_index()
df_cat["Margin"] = (df_cat["Profit"]/df_cat["Revenue"]*100).round(1)
df_monthly = df.groupby(["Year","Month_Name","Quarter"])["Revenue"].sum().reset_index()

with pd.ExcelWriter(os.path.join(BASE_DIR, "sales_analysis_results.xlsx"), engine="openpyxl") as writer:
    df.to_excel(writer, sheet_name="Raw Data", index=False)
    df_summary.to_excel(writer, sheet_name="KPI Summary", index=False)
    df_cat.to_excel(writer, sheet_name="Category Analysis", index=False)
    df_monthly.to_excel(writer, sheet_name="Monthly Revenue", index=False)
    df.groupby("Region")[["Revenue","Profit"]].sum().reset_index().to_excel(writer, sheet_name="Region Analysis", index=False)
    df.groupby("Channel")[["Revenue","Profit"]].sum().reset_index().to_excel(writer, sheet_name="Channel Analysis", index=False)
    df.groupby("Product")["Revenue"].sum().nlargest(20).reset_index().to_excel(writer, sheet_name="Top Products", index=False)

print("Excel workbook saved.")
