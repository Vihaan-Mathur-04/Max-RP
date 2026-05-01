import pandas as pd
import re


# ----------------------------
# Strong post-op indicators
# ----------------------------

POST_OP_KEYWORDS = [

    # ----------------------------
    # 🔴 Explicit post-op phrases (HIGH CONFIDENCE)
    # ----------------------------
    r"post[\s\-]?operative",
    r"post[\s\-]?op",
    r"status[\s\-]?post",
    r"post[\s\-]?surgical",

    # ----------------------------
    # 🔴 Joint replacement / prosthesis
    # ----------------------------
    r"knee[\s\-]?replacement",
    r"hip[\s\-]?replacement",
    r"joint[\s\-]?replacement",
    r"arthroplasty",
    r"prosthesis",
    r"prosthetic",

    # ----------------------------
    # 🔴 Implants / hardware (STRICT WORD MATCH)
    # ----------------------------
    r"\bimplant\b",
    r"\bhardware\b",
    r"\bplate\b",
    r"\bplates\b",
    r"\bscrew\b",
    r"\bscrews\b",
    r"\brod\b",
    r"\brods\b",
    r"\bnail\b",
    r"\bnails\b",
    r"\bpin\b",
    r"\bpins\b",

    # ----------------------------
    # 🔴 Fixation procedures
    # ----------------------------
    r"internal[\s\-]?fixation",
    r"external[\s\-]?fixation",
    r"\bfixator\b",
    r"\bfixation\b",

    # ----------------------------
    # 🔴 Surgical procedures / follow-up context
    # ----------------------------
    r"revision[\s\-]?surgery",
    r"post[\s\-]?procedure",
    r"operative[\s\-]?site",
    r"surgical[\s\-]?site",

    # ----------------------------
    # 🔴 Strong contextual phrases
    # ----------------------------
    r"in[\s\-]?situ[\s\-]?implant",
    r"implant[\s\-]?in[\s\-]?situ",
    r"prosthesis[\s\-]?in[\s\-]?place"
]

# ----------------------------
# Negation patterns
# ----------------------------

NEGATION_TERMS = [
    r"no",
    r"no evidence of",
    r"without",
    r"absent",
    r"not seen",
    r"no signs of"
]


# Compile keyword regex
KEYWORD_PATTERN = re.compile("|".join(POST_OP_KEYWORDS), re.IGNORECASE)

# Compile negation regex (used dynamically)
NEGATION_PATTERN = re.compile("|".join(NEGATION_TERMS), re.IGNORECASE)


# ----------------------------
# Negation-aware check
# ----------------------------

def is_negated(text, match_start):
    """
    Check if a keyword match is negated by looking
    at a window before the match.
    """
    window_size = 50  # characters before keyword
    start = max(0, match_start - window_size)
    context = text[start:match_start]

    return bool(NEGATION_PATTERN.search(context))


def is_post_operative(text):

    if pd.isna(text):
        return False

    for match in KEYWORD_PATTERN.finditer(text):
        if not is_negated(text, match.start()):
            return True  # confirmed post-op

    return False  # either no keyword or negated


# ----------------------------
# Main processing
# ----------------------------

def filter_hka_reports(input_file, output_file="filtered_hka_reports.xlsx"):

    df = pd.read_excel(input_file)

    if "Report" not in df.columns:
        raise ValueError("Column 'Report' not found.")

    # 🔹 Rows 2–199 (Excel → pandas)
    df_subset = df.iloc[1:199].copy()

    # 🔹 Apply filter
    df_subset["Post_Op_Flag"] = df_subset["Report"].apply(is_post_operative)

    filtered_df = df_subset[df_subset["Post_Op_Flag"] == False]

    # Drop helper column
    filtered_df = filtered_df.drop(columns=["Post_Op_Flag"])

    # Save
    filtered_df.to_excel(output_file, index=False)

    print(f"Filtered HKA reports saved to: {output_file}")


# ----------------------------
# RUN
# ----------------------------

if __name__ == "__main__":

    INPUT_FILE = r"C:\Users\Vihaan\OneDrive\Desktop\Max RP\Mix_Reports (1).xlsx"

    filter_hka_reports(INPUT_FILE)