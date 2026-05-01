import pandas as pd
import asyncio
import json
from backend.council import run_full_council


async def process_reports(input_file, gt_file):

    df_input = pd.read_excel(input_file)
    df_gt = pd.read_excel(gt_file)

    df_input.columns = df_input.columns.str.strip()
    df_gt.columns = df_gt.columns.str.strip()

    # Merge ground truth
    df = df_input.merge(df_gt, left_on="ID", right_on="report_id")

    df_subset = df.head(10)  # only first 10

    tasks = []

    for _, row in df_subset.iterrows():
        report = row["Report"]
        tasks.append(run_full_council(report))

    results = await asyncio.gather(*tasks)

    final_rows = []

    for i, result in enumerate(results):

        row = df_subset.iloc[i]

        # ✅ unpack council output
        stage1, stage2, stage3 = result

        base = {
            "report_id": row["ID"],
            "report_text": row["Report"],
            "GT_left": row["left_birads"],
            "GT_right": row["right_birads"],
            "GT_acr": row["acr"]
        }

        # 🔥 CHAIRMAN (LLAMA) — now expects JSON output
        try:
            chair_parsed = json.loads(stage3["response"])
        except:
            chair_parsed = {
                "left_birads": None,
                "right_birads": None,
                "acr": None
            }

        base["llama_left"] = chair_parsed["left_birads"]
        base["llama_right"] = chair_parsed["right_birads"]
        base["llama_acr"] = chair_parsed["acr"]

        final_rows.append(base)

    final_df = pd.DataFrame(final_rows)

    return final_df


async def main():

    input_file = r"C:\\Users\\Vihaan\\OneDrive\\Desktop\\Max RP\\standardized_reports.xlsx"
    gt_file = r"C:\\Users\\Vihaan\\OneDrive\\Desktop\\Max RP\\ground_truth.xlsx"

    df = await process_reports(input_file, gt_file)

    df.to_excel("final_structured_output.xlsx", index=False)


if __name__ == "__main__":
    asyncio.run(main())