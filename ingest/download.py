import re       # For pattern search (regEx)
from pathlib import Path  # For file path manipulation
from urllib.parse import urljoin  # For URL manipulation, turns link into a full URL
import requests  # For downloading files

# Path to the raw data directory (where data will be downloaded to)
# __file__ is ingest\download.py
# .resolve() turns it into the full absolute path
# the first .parent gives ingest\
# / "data" / "raw" adds the folders, so you get <repo>\data\raw
# It always lands in the same place, whichever folder your terminal is in. The / is how Path joins parts, and you never type backslashes yourself.
RAW_DIR = Path(__file__).resolve().parent.parent / "data" / "raw"  

# dictionary that gets sent with every web request
# The User-Agent says who is asking. Python's requests announces itself as a script by default
# This one says "Mozilla/5.0 ... portfolio project", so the request looks like a normal browser and also states what it's for. You pass it in with requests.get(url, headers=HEADERS)
HEADERS = {"User-Agent": "Mozilla/5.0 (au-jobs-wages-warehouse; portfolio project)"}

JSA_PAGE = "https://www.jobsandskills.gov.au/data/internet-vacancy-index"
ABS = "https://www.abs.gov.au/statistics/economy/price-indexes-and-inflation"
WPI_PAGE = f"{ABS}/wage-price-index-australia/latest-release"
CPI_PAGE = f"{ABS}/consumer-price-index-australia/latest-release"

# name: (page that always links to the newest release, pattern for the file link)
SOURCES = {
    "jsa_ivi_anzsco4_states": (JSA_PAGE, r"internet_vacancies_anzsco4_occupations_states_and_territories[^\"]*\.xlsx"),
    "jsa_ivi_anzsco2_regions": (JSA_PAGE, r"internet_vacancies_anzsco2_occupations_ivi_regions[^\"]*\.xlsx"),
    "abs_wpi_5b": (WPI_PAGE, r"634505b\.xlsx"),
    "abs_wpi_2b": (WPI_PAGE, r"634502b\.xlsx"),
    "abs_cpi_17": (CPI_PAGE, r"6401017\.xlsx"),
}


def find_file_url(page_url, pattern):
    # sends HTTP GET request to address in page_url
    # headers is a dictionary that gets sent with every web request, so the server knows what is asking for the page and not refused
    # timeout=60 means if the server doesn't respond in 60 seconds, give up and raise an error
    page = requests.get(page_url, headers=HEADERS, timeout=60)
    page.raise_for_status() #raises an eror if the request failed (e.g. 404 or 500)
    match = re.search(r'href="([^"]*' + pattern + ')"', page.text)  # search for the pattern in the page text, and capture the link in a group
    if not match:
        raise RuntimeError(f"No link matching {pattern} on {page_url}")
    return urljoin(page_url, match.group(1))

def download(url, folder):
    # Keep the release folder in the name: ABS reuses 634505b.xlsx every quarter.
    release, filename = url.split("/")[-2:]  # take the last two parts of the URL path, e.g. "2023-07-20/634505b.xlsx" and stores them on release and filename
    target = folder / f"{release}_{filename}"  # join the folder path with the release and filename, e.g. data/raw/2023-07-20_634505b.xlsx
    if target.exists():
        print(f"Already have {target.name}")
        return target
    folder.mkdir(parents=True, exist_ok=True) # create the folder if it doesn't exist
    response = requests.get(url, headers=HEADERS, timeout=120) # download the file
    response.raise_for_status() # raises an error if the download failed
    target.write_bytes(response.content) # write the downloaded content to the file
    print(f"Saved {target.name} ({len(response.content) / 1_000_000:.1f} MB)")
    return target

def main():
    failed = [] 
    for name, (page_url, pattern) in SOURCES.items():
        try:
            download(find_file_url(page_url, pattern), RAW_DIR / name)
        except (requests.RequestException, RuntimeError) as error:
            print(f"Could not download {name}: {error}")
    if failed:
        print("Download these by hand into data/raw/<name>/:", ", ".join(failed))

if __name__ == "__main__":
    main()