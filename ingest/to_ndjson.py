import datetime as dt       # loads Python's date and time tools,
import shutil               # loads file-handling helpers. The usual use in a script like this is clearing out an old folder before rewriting it
from pathlib import Path    # for building folder and file paths without typing backslashes

import pandas as pd         # Python library for tables.

ROOT = Path(__file__).resolve().parent.parent # the root of the project, e.g. C:\Users\jayla\Desktop\au-jobs-wages-warehouse
RAW_DIR = ROOT / "data" / "raw" # the folder where the downloaded files are stored
LANDING_DIR = ROOT / "data" / "landing" # the folder where the ndjson files will be stored


# folder in data/raw: (RAW table it loads into, sheets to keep, row that holds the column names)
# SHEETS is a lookup dictionary that thells the script what to do with each source folder.
# Each line has the form folder name: (table, sheetts, header row)
SHEETS = {
    "jsa_ivi_anzsco4_states": ("JSA_IVI_ANZSCO4_STATES", ["4 digit 3 month average"], 0),
    "jsa_ivi_anzsco2_regions": ("JSA_IVI_ANZSCO2_REGIONS", ["Averaged", "Indexed"], 0),
    "abs_wpi_5b": ("ABS_WPI", ["Data1"], 9),
    "abs_wpi_2b": ("ABS_WPI", ["Data1"], 9),
    "abs_cpi_17": ("ABS_CPI", ["Data1"], 9),
}


# this function turns any column header into clean text, with dates written as YYYY-MM-DD. 
def as_text(value):
    """Column names as text. JSA month headers are Excel day numbers (46327 = 2026-11-01)."""
    if isinstance(value, (dt.datetime, pd.Timestamp)):  #checks if the value is a datetime object or a pandas Timestamp object
        return value.strftime("%Y-%m-%d")   # formats that date as text such as 2026-11-01 and ends the function.
    if isinstance(value, (int, float)) and 30000 < value < 80000: #checks if the value is a number and falls within the range of Excel date serial numbers (which represent dates as the number of days since January 1, 1900)
        return (dt.date(1899, 12, 30) + dt.timedelta(day=int(value))).isoformat()   # starts at Excel's "day zero" (1899-12-30), adds that many days with timedelta, and .isoformat() writes the result as 2026-11-01. int(value) removes any decimals.
    return str(value).strip() # fallback for everything else, such as ANZSCO_CODE. It converts the value to text and trims spaces from both ends.

def clean_cell(value):
    """Dates become 'YYYY-MM-DD' text; blank or space-only cells become None (null in JSON)."""
    if isinstance(value, (dt.datetime, pd.Timestamp)): #checks if the value is a datetime object or a pandas Timestamp object
        return value.strftime("%Y-%m-%d")   # if the cell is a real date, return it as "YYYY-MM-DD" text. JSON has no date type, so dates must be text, the same reason as in as_text.
    if isinstance(value, str) and not value.strip():  # if it's a string and it's empty or only spaces
        return None     #becomes null in JSON
    return value  # fallback for everything else, such as ANZSCO_CODE. It returns the value unchanged.

def newest_xlsx(folder):
    """Newest .xlsx in the folder by modified time, whatever its name. Skips Excel's ~$ lock files."""
    files = [p for p in (RAW_DIR / folder).glob("*.xlsx") if not p.name.startswith("~$")] # collects every .xlsx in data\raw\<folder>, skipping Excel's temporary ~$ lock files.
    if not files: # if the folder has no excel file (e.g., the download script failed or hasn't been run yet), raise an error with a message telling the user what to do.
        raise FileNotFoundError(f"No .xlsx in data/raw/{folder}. Run download.py or save the file there by hand.")
    return max(files, key=lambda p: p.stat().st_mtime) # returns the file with the latest modified time, .st_mtime is that timestamp as a number (larger the most recent)


def sheet_to_ndjson(xslx, sheet, header_row, out_file):
    df = pd.read_excel(xslx, sheet_name = sheet, header = None, dtype = object) # reads the sheet into a pandas DataFrame, with no header row and all cells as text (object)
    df = df.map(clean_cell) # applies the clean_cell function to every cell in the DataFrame, cleaning up dates and blank cells
    df = df.dropna(axis = "columns", how = "all") # drops any columns that are completely empty (all cells are NaN) -- for empty columns at the right of the sheets

    columns = [as_text(v) for v in df.iloc[header_row]] # takes the header row and applies as_text to each cell, producing a list of column names
    if header_row > 0:
        # ABS: the Series ID row names the columns; column A holds the period
        # (or the label of a metadata row such as Unit or Series Type).
        columns[0] = "period" # renames the first column to "period" for ABS sheets, which is the standard name for the date column in the warehouse
        df.iat[0, 0] = "Series Description" # renames the first cell of the first row to "Series Description" for ABS sheets, which is the standard name for the description column in the warehouse
    df.columns = columns 
    df = df.drop(index = header_row)
    df = df.dropna(how="all") # drops any rows that are completely empty (all cells are NaN) -- for empty rows at the bottom of the sheets
    # Blank cells inside a row (CPI Darwin before 1980, the first Percentage Change row) stay as null.
    df.to_json(out_file, orient="records", lines=True, force_ascii=False) # writes the DataFrame to a newline-delimited JSON file, with one JSON object per row, and allows non-ASCII characters (e.g., accents) to be written as-is instead of escaped.
    print(f"{out_file.parent.name}/{out_file.name}: {len(df)} rows")


def main():
    shutil.rmtree(LANDING_DIR, ignore_errors = True) # deletes the landing folder and all its contents, ignoring errors if it doesn't exist
    for folder, (table, sheets, header_row) in SHEETS.items(): # unpacking: loops over each source folder and its corresponding table, sheets, and header row
        newest = newest_xlsx(folder) # finds the newest .xlsx file in the source folder
        print(f"Using data/raw/{folder}/{newest.name}")
        out_dir = LANDING_DIR / table # creates the output directory path for the table
        out_dir.mkdir(parents = True, exist_ok = True) # creates the output directory if it doesn't exist
        for sheet in sheets: 
            slug = sheet.lower().replace(" ", "_") # creates a slug for the sheet name by converting it to lowercase and replacing spaces with underscores
            sheet_to_ndjson(newest, sheet, header_row, out_dir / f"{folder}__{slug}.ndjson") # calls the sheet_to_ndjson function to convert the sheet to ndjson and save it in the output directory with a filename that includes the folder and slug

if __name__ == "__main__":
    main() # calls the main function to execute the script