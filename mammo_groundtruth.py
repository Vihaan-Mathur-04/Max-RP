import pandas as pd
import re


def normalize(val):
    """
    Normalize BI-RADS value (handles 'O' → 0)
    """
    if val is None:
        return None
    val = val.lower()
    return 0 if val == 'o' else int(val)


def extract_birads(text):
    """
    Extract LEFT and RIGHT BI-RADS with proper fallback logic.
    """

    text = str(text)

    # --- LEFT ---
    left_match = re.search(
        r'left[^.]{0,60}?bi[\s\-]?rad[s]?[^0-9o]{0,10}([0-5o])',
        text,
        re.IGNORECASE
    )

    # --- RIGHT ---
    right_match = re.search(
        r'right[^.]{0,60}?bi[\s\-]?rad[s]?[^0-9o]{0,10}([0-5o])',
        text,
        re.IGNORECASE
    )

    left = normalize(left_match.group(1)) if left_match else None
    right = normalize(right_match.group(1)) if right_match else None

    # --- GLOBAL BI-RADS ---
    global_match = re.search(
        r'bi[\s\-]?rad[s]?[^0-9o]{0,10}([0-5o])',
        text,
        re.IGNORECASE
    )

    global_val = normalize(global_match.group(1)) if global_match else None

    # --- LOGIC HANDLING ---

    # Case 1: Both sides found → ideal
    if left is not None and right is not None:
        return left, right

    # Case 2: Only one side found → copy cautiously
    if left is not None and right is None:
        return left, left

    if right is not None and left is None:
        return right, right

    # Case 3: No side info → use global
    if global_val is not None:
        return global_val, global_val

    return None, None


def extract_acr(text):
    """
    Extract FIRST ACR letter (A–D), robust to variations.
    """

    text = str(text)

    match = re.search(
        r'acr[^A-D]{0,20}([A-D])',
        text,
        re.IGNORECASE
    )

    if match:
        return match.group(1).upper()

    return None


def generate_ground_truth(input_file):

    df = pd.read_excel(input_file)
    df.columns = df.columns.str.strip()

    results = []

    for _, row in df.iterrows():

        report_id = row["ID"]
        report_text = row["Report"]

        left, right = extract_birads(report_text)
        acr = extract_acr(report_text)

        results.append({
            "report_id": report_id,
            "report_text": report_text,
            "left_birads": left,
            "right_birads": right,
            "acr": acr
        })

    return pd.DataFrame(results)


def main():

    input_file = r"standardized_reports.xlsx"

    gt_df = generate_ground_truth(input_file)

    gt_df.to_excel("ground_truth.xlsx", index=False)


if __name__ == "__main__":
    main()