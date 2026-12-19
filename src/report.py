"""Run every query in sql/, save the result tables, draw the figures, build the site."""
import pathlib

import duckdb
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from publish import build

SQL_DIR = pathlib.Path("sql")
RESULTS = pathlib.Path("results")
FIGS = pathlib.Path("figures")
DB = pathlib.Path("data/retail.duckdb")

BLUE, ORANGE, GREY = "#1f4e79", "#c8553d", "#8a8a8a"
REPO = "JashanBansal007/online-retail-analysis"


def run(con, name):
    df = con.execute((SQL_DIR / name).read_text()).df()
    df.to_csv(RESULTS / name.replace(".sql", ".csv"), index=False)
    return df


def style(ax, title, xlabel="", ylabel=""):
    ax.set_title(title, fontsize=12, loc="left", fontweight="bold")
    ax.set_xlabel(xlabel, fontsize=10)
    ax.set_ylabel(ylabel, fontsize=10)
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="y", alpha=0.25, linewidth=0.6)
    ax.set_axisbelow(True)


def fig_monthly(df):
    fig, ax = plt.subplots(figsize=(9, 4.4))
    ax.bar(df["month"], df["revenue"] / 1000, color=BLUE, width=0.68)
    for label, value in zip(df["month"], df["revenue"]):
        if label.endswith("-11"):
            ax.text(label, value / 1000 + 18, f"{value/1000:.0f}k", ha="center", fontsize=8, color=ORANGE)
    style(ax, "Monthly revenue, December 2009 to December 2011", "Month", "Revenue (thousand pounds)")
    ax.tick_params(axis="x", rotation=90, labelsize=7.5)
    fig.tight_layout()
    fig.savefig(FIGS / "fig1_monthly_revenue.png", dpi=150)
    plt.close(fig)


def fig_concentration(df):
    fig, ax = plt.subplots(figsize=(7.4, 4.4))
    x = df["decile"] * 10
    ax.plot(x, df["cumulative_share_pct"], marker="o", color=BLUE, linewidth=2)
    ax.plot([0, 100], [0, 100], linestyle="--", color=GREY, linewidth=1.2)
    ax.text(58, 52, "if revenue were spread evenly", color=GREY, fontsize=8, rotation=30)
    ax.annotate(f"{df['cumulative_share_pct'].iloc[0]:.0f}% of revenue\nfrom the top 10% of customers",
                (10, df["cumulative_share_pct"].iloc[0]),
                textcoords="offset points", xytext=(14, -30), fontsize=9, color=ORANGE)
    ax.set_xlim(0, 105)
    ax.set_ylim(0, 105)
    style(ax, "Cumulative share of revenue by customer decile",
          "% of customers, richest first", "% of revenue")
    fig.tight_layout()
    fig.savefig(FIGS / "fig2_customer_concentration.png", dpi=150)
    plt.close(fig)


def fig_cohorts(df):
    pivot = df.pivot(index="cohort", columns="month_offset", values="retention_pct")
    sizes = df.drop_duplicates("cohort").set_index("cohort")["cohort_size"]
    fig, ax = plt.subplots(figsize=(9.4, 4.6))
    im = ax.imshow(pivot.values, cmap="Blues", vmin=0, vmax=45, aspect="auto")
    ax.set_xticks(range(len(pivot.columns)))
    ax.set_xticklabels(pivot.columns, fontsize=8.5)
    ax.set_yticks(range(len(pivot.index)))
    ax.set_yticklabels([f"{c} (n={sizes[c]})" for c in pivot.index], fontsize=8.5)
    for i in range(pivot.shape[0]):
        for j in range(pivot.shape[1]):
            value = pivot.values[i, j]
            if pd.notna(value):
                ax.text(j, i, f"{value:.0f}", ha="center", va="center", fontsize=7.5,
                        color="white" if value > 24 else "#333333")
    ax.set_title("Share of a signup cohort still buying, by months since first order (%)",
                 fontsize=11, loc="left", fontweight="bold", pad=10)
    ax.set_xlabel("Months since first order", fontsize=10)
    ax.set_ylabel("Cohort", fontsize=10)
    ax.grid(False)
    fig.colorbar(im, ax=ax, label="Retention (%)", fraction=0.03)
    fig.tight_layout()
    fig.savefig(FIGS / "fig3_cohort_retention.png", dpi=150)
    plt.close(fig)


def fig_rfm(df):
    order = df.sort_values("segment", ascending=False)
    fig, ax = plt.subplots(figsize=(8.6, 4.4))
    y = list(range(len(order)))
    ax.barh([i + 0.19 for i in y], order["share_of_customers_pct"], height=0.36,
            color=GREY, label="Share of customers")
    ax.barh([i - 0.19 for i in y], order["share_of_revenue_pct"], height=0.36,
            color=BLUE, label="Share of revenue")
    ax.set_yticks(y)
    ax.set_yticklabels([s.split(". ", 1)[-1] for s in order["segment"]], fontsize=9)
    for i, (cust, rev) in enumerate(zip(order["share_of_customers_pct"], order["share_of_revenue_pct"])):
        ax.text(cust + 0.6, i + 0.19, f"{cust:.0f}%", va="center", fontsize=8, color="#555555")
        ax.text(rev + 0.6, i - 0.19, f"{rev:.0f}%", va="center", fontsize=8, color=BLUE)
    ax.set_xlim(0, max(order["share_of_revenue_pct"].max(), order["share_of_customers_pct"].max()) * 1.2)
    style(ax, "RFM segments: customers against revenue", "% of total", "")
    ax.grid(axis="x", alpha=0.25, linewidth=0.6)
    ax.grid(axis="y", visible=False)
    ax.legend(frameon=False, fontsize=9, loc="lower right")
    fig.tight_layout()
    fig.savefig(FIGS / "fig4_rfm_segments.png", dpi=150)
    plt.close(fig)


def fig_cleaning(df):
    fig, ax = plt.subplots(figsize=(9, 4.2))
    ax.barh(df["step"], df["lines"] / 1000, color=BLUE, height=0.62)
    for y, (lines, share) in enumerate(zip(df["lines"], df["share_of_raw_pct"])):
        ax.text(lines / 1000 + 8, y, f"{lines:,} lines ({share:.0f}% of raw)", va="center",
                fontsize=8, color="#444444")
    ax.invert_yaxis()
    ax.set_xlim(0, df["lines"].max() / 1000 * 1.35)
    style(ax, "Cleaning waterfall: lines remaining after each rule", "Lines (thousands)", "")
    ax.grid(axis="x", alpha=0.25, linewidth=0.6)
    ax.grid(axis="y", visible=False)
    fig.tight_layout()
    fig.savefig(FIGS / "fig5_cleaning_waterfall.png", dpi=150)
    plt.close(fig)


def main():
    RESULTS.mkdir(exist_ok=True)
    FIGS.mkdir(exist_ok=True)
    con = duckdb.connect(str(DB))

    frames = {}
    for path in sorted(SQL_DIR.glob("*.sql")):
        if path.name.startswith("00_"):
            con.execute(path.read_text())
            print(f"== {path.stem}: view created")
            continue
        frames[path.stem] = run(con, path.name)
        print(f"\n== {path.stem}\n{frames[path.stem].to_string(index=False)}")

    clean = frames["01_cleaning_waterfall"]
    monthly = frames["02_monthly_revenue"]
    conc = frames["03_customer_concentration"]
    top = frames["03b_top_customers"]
    cohorts = frames["04_cohort_retention"]
    rfm = frames["05_rfm_segments"]
    orders = frames["06_order_distribution"]
    country = frames["07_country_split"]
    returns = frames["08_returns"]

    fig_monthly(monthly)
    fig_concentration(conc)
    fig_cohorts(cohorts)
    fig_rfm(rfm)
    fig_cleaning(clean)

    raw_lines = int(clean["lines"].iloc[0])
    final_lines = int(clean["lines"].iloc[-1])
    final_value = float(con.execute("SELECT sum(quantity * price) FROM sales").fetchone()[0])
    customers = int(orders["customers"].sum())
    top10 = float(conc["cumulative_share_pct"].iloc[0])
    one_order_customers = float(orders["share_of_customers_pct"].iloc[0])
    one_order_revenue = float(orders["share_of_revenue_pct"].iloc[0])
    month1 = cohorts[cohorts["month_offset"] == 1]["retention_pct"].mean()
    month12 = cohorts[cohorts["month_offset"] == 12]["retention_pct"].mean()
    uk_share = float(country["share_of_revenue_pct"].iloc[0])
    champion_rev = float(rfm.loc[rfm["segment"] == "1. Champions", "share_of_revenue_pct"].iloc[0])
    champion_cust = float(rfm.loc[rfm["segment"] == "1. Champions", "share_of_customers_pct"].iloc[0])
    aov = float(monthly["avg_order_value"].mean())
    returns_pct = 100.0 * returns["cancelled_value"].sum() / returns["sales_value"].sum()
    peak = monthly.loc[monthly["revenue"].idxmax()]

    lines = [
        "# Key numbers (generated by src/report.py)",
        "",
        f"- Raw lines: {raw_lines:,}; analysis lines: {final_lines:,}; revenue: {final_value:,.0f}",
        f"- Customers: {customers:,}; average order value: {aov:.2f}",
        f"- Peak month: {peak['month']} with {peak['revenue']:,.0f}",
        f"- Top 10% of customers: {top10:.1f}% of revenue; top 1%: {top['share_of_revenue_pct'].iloc[0]:.1f}%",
        f"- One-order customers: {one_order_customers:.1f}% of customers, {one_order_revenue:.1f}% of revenue",
        f"- Month 1 retention: {month1:.1f}%; month 12: {month12:.1f}%",
        f"- Champions: {champion_cust:.1f}% of customers, {champion_rev:.1f}% of revenue",
        f"- UK share of revenue: {uk_share:.1f}%; cancellations {returns_pct:.1f}% of sales",
        "",
        "## Cleaning waterfall",
        clean.to_string(index=False),
        "",
        "## Concentration",
        conc.to_string(index=False),
        "",
        "## Order distribution",
        orders.to_string(index=False),
        "",
        "## RFM segments",
        rfm.to_string(index=False),
        "",
        "## Countries",
        country.to_string(index=False),
        "",
        "## Returns",
        returns.to_string(index=False),
    ]
    (RESULTS / "findings.md").write_text("\n".join(lines) + "\n")

    body = f"""
  <div class="note">Every number below comes from a query in <code>sql/</code>, run on the public
  UCI Online Retail II dataset: 1.07 million invoice lines from a UK online giftware wholesaler,
  December 2009 to December 2011.</div>

  <h2>What the data says</h2>
  <ul>
    <li><strong>{final_lines:,} clean sales lines and {final_value/1e6:.1f}M in revenue</strong> after removing
        duplicates, cancellations, non-product codes and lines with no customer ID.</li>
    <li><strong>The top 10% of customers bring in {top10:.0f}% of revenue.</strong> The top 1%
        ({int(top['customers'].iloc[0])} customers) bring in {top['share_of_revenue_pct'].iloc[0]:.0f}%.</li>
    <li><strong>{one_order_customers:.0f}% of customers buy once and never return,</strong> and they account for
        {one_order_revenue:.0f}% of revenue.</li>
    <li><strong>Retention falls away after the first month.</strong> On average {month1:.0f}% of a signup cohort
        buys again the next month, and {month12:.0f}% is still buying a year later.</li>
    <li><strong>November is the year's peak,</strong> at {peak['revenue']/1000:.0f}k in {peak['month']}.
        This is a Christmas business.</li>
    <li><strong>Cancellations run at {returns_pct:.1f}% of sales.</strong></li>
  </ul>

  <h2>The charts</h2>
  """
    figures = [
        ("fig5_cleaning_waterfall.png", "Cleaning: how many lines each rule removes, and the value left."),
        ("fig1_monthly_revenue.png", "Monthly revenue. The two Novembers are the year's peak; December 2011 is a part month."),
        ("fig2_customer_concentration.png", "Revenue concentration: the top decile of customers against an even spread."),
        ("fig3_cohort_retention.png", "Cohort retention by month since first order, January to November 2010 signups."),
        ("fig4_rfm_segments.png", "RFM segments: share of customers against share of revenue."),
    ]
    build(
        title="Where the revenue comes from",
        subtitle="An analysis of 1.07 million invoice lines from a UK online retailer, 2009 to 2011",
        body_html=body,
        figures=figures,
        repo=REPO,
        footer="Data: UCI Machine Learning Repository, Online Retail II (CC BY 4.0).",
    )
    print("\nwrote results/findings.md,", len(list(FIGS.glob('*.png'))), "figures, and docs/index.html")


if __name__ == "__main__":
    main()
