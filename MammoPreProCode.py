import pandas as pd


def filter_and_extract_reports(counts_file, original_file, output_file="filtered_reports.xlsx"):
    
    # Load the counts file (birad_acr_counts.xlsx)
    counts_df = pd.read_excel(counts_file)

    # Load the original mammography dataset
    original_df = pd.read_excel(original_file)

    # Ensure required columns exist
    required_counts = ["Report_ID", "BIRAD_Mentions", "ACR_Mentions"]
    required_original = ["ID", "Report"]

    for col in required_counts:
        if col not in counts_df.columns:
            raise ValueError(f"{col} missing in counts file")

    for col in required_original:
        if col not in original_df.columns:
            raise ValueError(f"{col} missing in original dataset")

    # 🔹 Filter out rows where BIRAD or ACR count = 0
    filtered_counts = counts_df[
        (counts_df["BIRAD_Mentions"] != 0) &
        (counts_df["ACR_Mentions"] != 0)
    ]

    # 🔹 Match IDs with original dataset
    merged = filtered_counts.merge(
        original_df,
        left_on="Report_ID",
        right_on="ID",
        how="left"
    )

    # 🔹 Keep only required columns
    output_df = merged[[
        "ID",
        "Report",
        "BIRAD_Mentions",
        "ACR_Mentions"
    ]]

    # Save output
    output_df.to_excel(output_file, index=False)

    print(f"Filtered reports saved to: {output_file}")


if __name__ == "__main__":

    # =====================================
    # 🔽 INPUT FILES
    COUNTS_FILE = r"C:\Users\Vihaan\OneDrive\Desktop\Max RP\birad_acr_counts.xlsx"
    ORIGINAL_DATASET = r"C:\Users\Vihaan\OneDrive\Desktop\Max RP\Mix_Reports (1).xlsx"
    # =====================================

    filter_and_extract_reports(COUNTS_FILE, ORIGINAL_DATASET)