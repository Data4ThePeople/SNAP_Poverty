"""Download USDA FNS SNAP files and the Census SAIPE SNAP model-input files (raw, untouched)."""
import requests, zipfile, io
from common import RAW, UA

FNS = "https://www.fns.usda.gov/sites/default/files/resource-files/"
FILES = {
    "fns_fy69tocurrent.zip": FNS + "snap-zip-fy69tocurrent-11.zip",   # state monthly, FY69 to current
    "fns_388a_project_area.zip": FNS + "snap-zip-fns388a-2.zip",      # county/project area, Jan and July
    "fns_persons.xlsx": FNS + "snap-persons-11.xlsx",
    "census_cntysnap.xls": "https://www2.census.gov/programs-surveys/saipe/datasets/time-series/model-tables/cntysnap.xls",
    "census_statesnap.xls": "https://www2.census.gov/programs-surveys/saipe/datasets/time-series/model-tables/statesnap.xls",
}
for name, url in FILES.items():
    r = requests.get(url, headers=UA, timeout=300)
    r.raise_for_status()
    (RAW / name).write_bytes(r.content)
    print(name, len(r.content) // 1024, "KB")
    if name.endswith(".zip"):
        d = RAW / name[:-4]
        d.mkdir(exist_ok=True)
        zipfile.ZipFile(io.BytesIO(r.content)).extractall(d)
