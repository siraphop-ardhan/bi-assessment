#!/usr/bin/env python
import argparse, pandas as pd, numpy as np, os

def norm_status(s):
    s = str(s).strip()
    if "Shopee < CPT" in s: return "Shopee < CPT"
    if "Shopee = CPT" in s: return "Shopee = CPT"
    if "Shopee > CPT" in s: return "Shopee > CPT"
    return "Others"

def item_status_from_models(g):
    sts = set(g["status_norm"])
    if "Shopee < CPT" in sts: return "Shopee < CPT"
    if "Shopee = CPT" in sts: return "Shopee = CPT"
    if "Shopee > CPT" in sts: return "Shopee > CPT"
    return "Others"

def main(python_xlsx: str, outdir: str = "outputs"):
    os.makedirs(outdir, exist_ok=True)
    pricing  = pd.read_excel(python_xlsx, sheet_name="pricing_project_dataset")
    platform = pd.read_excel(python_xlsx, sheet_name="platform_number")

    pricing["status_norm"] = pricing["shopee_model_competitiveness_status"].apply(norm_status)

    item_level = (pricing.groupby(["grass_region","shopee_item_id"], as_index=False)
                  .apply(item_status_from_models)
                  .rename(columns={None:"item_competitiveness_status"}))

    orders_by_item = (pricing.groupby(["grass_region","shopee_item_id"], as_index=False)
                      .agg(orders=("shopee_order","sum"), gmv_usd=("shopee_gmv_usd","sum")))
    item_level = item_level.merge(orders_by_item, on=["grass_region","shopee_item_id"], how="left")

    def coverage_and_net(df):
        total_items = df["shopee_item_id"].nunique()
        covered_mask = df["item_competitiveness_status"].isin(["Shopee < CPT","Shopee = CPT","Shopee > CPT"])
        covered_items = df.loc[covered_mask, "shopee_item_id"].nunique()
        item_coverage = covered_items / total_items if total_items else np.nan
        n_lt = df.loc[df["item_competitiveness_status"]=="Shopee < CPT","shopee_item_id"].nunique()
        n_eq = df.loc[df["item_competitiveness_status"]=="Shopee = CPT","shopee_item_id"].nunique()
        n_gt = df.loc[df["item_competitiveness_status"]=="Shopee > CPT","shopee_item_id"].nunique()
        covered_count = n_lt + n_eq + n_gt
        net_comp = (n_lt - n_gt) / covered_count if covered_count else np.nan
        return pd.Series({
            "Order Coverage (by Item)": item_coverage,
            "Net Competitiveness (by Item)": net_comp,
            "# of Item": total_items,
            "# items Shopee < CPT": n_lt,
            "# items Shopee = CPT": n_eq,
            "# items Shopee > CPT": n_gt,
            "# covered items": covered_items
        })

    region_metrics = item_level.groupby("grass_region").apply(coverage_and_net).reset_index()

    # Q3: top 30% of platform order by region -> count items among selected models
    platform_orders = platform.set_index("region")["platform order"].to_dict()
    def top30_items_by_region(df_region):
        region = df_region["grass_region"].iloc[0]
        denom = platform_orders.get(region, df_region["shopee_order"].sum())
        rdf = df_region.sort_values("shopee_order", ascending=False).copy()
        rdf["cum_ratio"] = rdf["shopee_order"].cumsum() / (denom if denom else 1)
        sel = rdf[(rdf["cum_ratio"] <= 0.30) | ((rdf["cum_ratio"].shift(fill_value=0) < 0.30) & (rdf["cum_ratio"] >= 0.30))]
        return pd.Series({"# of items in top 30% models by order": sel["shopee_item_id"].nunique()})
    top30 = pricing.groupby("grass_region").apply(top30_items_by_region).reset_index()

    region_metrics.to_csv(os.path.join(outdir, "python_test_region_metrics.csv"), index=False)
    top30.to_csv(os.path.join(outdir, "python_test_top30_items.csv"), index=False)

    print("Saved:", os.path.join(outdir, "python_test_region_metrics.csv"))
    print("Saved:", os.path.join(outdir, "python_test_top30_items.csv"))

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--python-xlsx", required=True, help="Path to '03 Python test and Dataset.xlsx'")
    ap.add_argument("--outdir", default="outputs")
    args = ap.parse_args()
    main(args.python_xlsx, args.outdir)
