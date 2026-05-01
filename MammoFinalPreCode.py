import pandas as pd
import re


# ----------------------------
# Conversion maps
# ----------------------------

letter_to_num = {
    "A": "1", "B": "2", "C": "3", "D": "4", "E": "5", "F": "6"
}

num_to_letter = {
    "1": "A", "2": "B", "3": "C", "4": "D"
}

roman_to_num = {
    "I": "1", "II": "2", "III": "3", "IV": "4", "V": "5", "VI": "6"
}

roman_to_letter = {
    "I": "A", "II": "B", "III": "C", "IV": "D"
}


# ----------------------------
# Conversion helpers
# ----------------------------

def convert_birad(val):
    val = val.upper()
    if val in letter_to_num:
        return letter_to_num[val]
    if val in roman_to_num:
        return roman_to_num[val]
    return val


def convert_acr(val):
    val = val.upper()
    if val in num_to_letter:
        return num_to_letter[val]
    if val in roman_to_letter:
        return roman_to_letter[val]
    return val


# ----------------------------
# Standardization function
# ----------------------------

def standardize_report(text):

    if pd.isna(text):
        return text

    # 🔹 Normalize names
    text = re.sub(r"\bbi[\s\-]?rad[s]?\b", "BI-RAD", text, flags=re.IGNORECASE)
    text = re.sub(r"\bacr\b", "ACR", text, flags=re.IGNORECASE)

    # ----------------------------
    # 🔹 1. BI-RAD GRADE pattern
    # ----------------------------
    def birad_grade(match):
        prefix = match.group(1)
        val = match.group(2)
        return f"{prefix} {convert_birad(val)}"

    text = re.sub(
        r"(BI-RAD[\s\-]*grade[\s\-]*)([A-Za-z0-9]+)",
        birad_grade,
        text,
        flags=re.IGNORECASE
    )

    # ----------------------------
    # 🔹 2. ACR GRADE pattern
    # ----------------------------
    def acr_grade(match):
        prefix = match.group(1)
        val = match.group(2)
        return f"{prefix} {convert_acr(val)}"

    text = re.sub(
        r"(ACR[\s\-]*grade[\s\-]*)([A-Za-z0-9]+)",
        acr_grade,
        text,
        flags=re.IGNORECASE
    )

    # ----------------------------
    # 🔹 3. BI-RAD DIRECT pattern (BI-RAD-II, BI-RAD IV, BI-RAD-A)
    # ----------------------------
    def birad_direct(match):
        prefix = match.group(1)
        val = match.group(2)
        return f"{prefix} {convert_birad(val)}"

    text = re.sub(
        r"(BI-RAD[\s\-]*)([A-Za-z]+|\d+)\b",
        birad_direct,
        text,
        flags=re.IGNORECASE
    )

    # ----------------------------
    # 🔹 4. ACR DIRECT pattern (ACR-II, ACR 2, ACRIII)
    # ----------------------------
    def acr_direct(match):
        prefix = match.group(1)
        val = match.group(2)
        return f"{prefix} {convert_acr(val)}"

    text = re.sub(
        r"(ACR[\s\-]*)([A-Za-z]+|\d+)\b",
        acr_direct,
        text,
        flags=re.IGNORECASE
    )

    return text


# ----------------------------
# Main processing
# ----------------------------

def standardize_dataset(input_file, output_file="standardized_reports.xlsx"):

    df = pd.read_excel(input_file)

    if "Report" not in df.columns:
        raise ValueError("Column 'Report' not found.")

    df["Report"] = df["Report"].apply(standardize_report)

    df.to_excel(output_file, index=False)

    print(f"Standardized dataset saved to: {output_file}")


# ----------------------------
# RUN
# ----------------------------

if __name__ == "__main__":

    INPUT_FILE = r"C:\Users\Vihaan\OneDrive\Desktop\Max RP\MammoPreprocessed.xlsx"

    standardize_dataset(INPUT_FILE)