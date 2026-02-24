
"""
Download or prepare all publicly available ADHD-related wearable datasets.
Author: Dr K (adapted for research reproducibility)
Note: Some datasets require manual approval or credentials; the script will notify you.
"""

import os
import requests
import zipfile
import gdown
from pathlib import Path

# ---------- CONFIG ----------
DATA_DIR = Path("datasets")
DATA_DIR.mkdir(exist_ok=True)

def download_file(url, dest_path):
    """Download file if not exists."""
    dest_path = Path(dest_path)
    if dest_path.exists():
        print(f"[✔] Already exists: {dest_path.name}")
        return
    print(f"[↓] Downloading {url}")
    try:
        r = requests.get(url, stream=True, timeout=60)
        r.raise_for_status()
        with open(dest_path, "wb") as f:
            for chunk in r.iter_content(chunk_size=8192):
                f.write(chunk)
        print(f"[✓] Saved to {dest_path}")
    except Exception as e:
        print(f"[!] Failed to download {url}: {e}")

def unzip_file(zip_path, extract_to):
    """Unzip if file is zip archive."""
    zip_path = Path(zip_path)
    if zip_path.suffix == ".zip":
        with zipfile.ZipFile(zip_path, "r") as zip_ref:
            zip_ref.extractall(extract_to)
        print(f"[✓] Extracted: {zip_path.name} -> {extract_to}")

# ---------- 1. HYPERAKTIV ----------
hyperaktiv_url = "https://datasets.simula.no/hyperaktiv/hyperaktiv-dataset.zip"
hyperaktiv_dest = DATA_DIR / "HYPERAKTIV" / "hyperaktiv-dataset.zip"
hyperaktiv_dest.parent.mkdir(exist_ok=True)

download_file(hyperaktiv_url, hyperaktiv_dest)
unzip_file(hyperaktiv_dest, hyperaktiv_dest.parent)

# ---------- 2. ExtraSensory Dataset ----------
extrasensory_url = "https://archive.org/download/ucsd-extrasensory/ExtraSensory.per_user_dataset.zip"
extrasensory_dest = DATA_DIR / "ExtraSensory" / "ExtraSensory.zip"
extrasensory_dest.parent.mkdir(exist_ok=True)

download_file(extrasensory_url, extrasensory_dest)
unzip_file(extrasensory_dest, extrasensory_dest.parent)

# ---------- 3. EEG ADHD Dataset (Mendeley Data) ----------
# Publicly accessible via DOI, but requires login for download.
print("""
[⚠] EEG ADHD Dataset (Mendeley Data)
URL: https://data.mendeley.com/datasets/6k4g25fhzg/1
Manual step required: Sign in to Mendeley and click "Download all files".
After downloading, place files into datasets/EEG_ADHD/
""")

# ---------- 4. Movement & Mental Health in Children (Zenodo, Apple Watch) ----------
mmhc_url = "https://zenodo.org/records/14875672/files/Movement_MentalHealth_Children.zip?download=1"
mmhc_dest = DATA_DIR / "Movement_MentalHealth_Children" / "Movement_MentalHealth_Children.zip"
mmhc_dest.parent.mkdir(exist_ok=True)

download_file(mmhc_url, mmhc_dest)
unzip_file(mmhc_dest, mmhc_dest.parent)

# ---------- 5. TDAH Repository (Zenodo, Eye-Tracking) ----------
tdah_url = "https://zenodo.org/records/10519124/files/TDAH_Dataset.zip?download=1"
tdah_dest = DATA_DIR / "TDAH_Repository" / "TDAH_Dataset.zip"
tdah_dest.parent.mkdir(exist_ok=True)

download_file(tdah_url, tdah_dest)
unzip_file(tdah_dest, tdah_dest.parent)

# ---------- 6. ABCD Fitbit data (restricted) ----------
print("""
[⚠] ABCD Fitbit Data (NIH/NIMH Data Archive)
URL: https://nda.nih.gov/abcd
Access requires registration and data-use agreement (DUA).
After access approval, download Fitbit files to datasets/ABCD_Fitbit/
""")

# ---------- 7. ESCAlife Sleep / Actigraphy Study ----------
print("""
[⚠] ESCAlife ADHD Sleep Dataset
URL: https://www.mdpi.com/2076-3425/11/12/1564
Data not directly downloadable; contact corresponding author for access.
Place received files into datasets/ESCAlife_Sleep/
""")

# ---------- 8. LemurDx Pilot Study ----------
print("""
[⚠] LemurDx Smartwatch Pilot Dataset
URL: https://formative.jmir.org/2022/4/e35803/
Contact authors via JMIR Formative Research for access to motion/context data.
Store data in datasets/LemurDx/
""")

# ---------- 9. Physiological Multimodal ADHD Task Data ----------
print("""
[⚠] Multimodal ADHD Physiological Dataset
URL: https://pmc.ncbi.nlm.nih.gov/articles/PMC11302198/
No direct download link. Request via corresponding author.
Store data in datasets/Physio_Multimodal/
""")

print("\n[✓] Dataset retrieval script completed.")
print("Folders created under ./datasets/. Manual steps remain for restricted datasets.")
