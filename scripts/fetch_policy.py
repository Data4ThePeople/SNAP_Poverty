"""State SNAP policy and participation-rate sources (raw, untouched)."""
import requests
from common import RAW, UA
ERS = "https://www.ers.usda.gov"
FNS = "https://www.fns.usda.gov/sites/default/files/resource-files/"
FILES = {
    "ers_snap_policy_database.xlsx": ERS + "/media/6472/snap-policy-database.xlsx",
    "ers_snap_policy_definitions.pdf": ERS + "/media/6474/snap-policy-database-variable-definitions-and-coding-descriptions.pdf",
    "fns_bbce_chart_nov2026.pdf": FNS + "snap-BBCEstatesChart-Nov2026.pdf",
    # BBCE web page as updated December 29, 2025 (the rule at the end of 2025), Wayback capture of June 1, 2026
    "fns_bbce_page_dec2025.html": "https://web.archive.org/web/20260601100556id_/https://www.fns.usda.gov/snap/broad-based-categorical-eligibility",
    "fns_participation_rates_2022.pdf": FNS + "ear-SNAP-Participation-Rates-2022.pdf",
    "fns_reaching_those_in_need_2022.pdf": FNS + "ear-snap-Reaching-Those-in-Need-2022.pdf",
}
for name, url in FILES.items():
    r = requests.get(url, headers=UA, timeout=300); r.raise_for_status()
    (RAW / name).write_bytes(r.content); print(name, len(r.content) // 1024, "KB")
