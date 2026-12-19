"""Download the UCI Online Retail II dataset (public, UCI machine learning repository)."""
import io
import pathlib
import sys
import urllib.request
import zipfile

URL = "https://archive.ics.uci.edu/static/public/502/online+retail+ii.zip"
RAW = pathlib.Path("data/raw")


def main():
    RAW.mkdir(parents=True, exist_ok=True)
    existing = list(RAW.glob("*.xlsx"))
    if existing and existing[0].stat().st_size > 40_000_000:
        print(f"data already present: {existing[0]} ({existing[0].stat().st_size/1e6:.1f} MB)")
        return
    print(f"downloading {URL}")
    with urllib.request.urlopen(URL, timeout=300) as response:
        blob = response.read()
    zipfile.ZipFile(io.BytesIO(blob)).extractall(RAW)
    files = list(RAW.glob("*.xlsx"))
    print(f"extracted {[f.name for f in files]} ({len(blob)/1e6:.1f} MB download)")
    if not files or files[0].stat().st_size < 40_000_000:
        sys.exit("download looks incomplete")


if __name__ == "__main__":
    main()
