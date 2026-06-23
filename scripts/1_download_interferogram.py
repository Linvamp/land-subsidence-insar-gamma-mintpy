from pathlib import Path
from datetime import datetime
import logging
import time

import pandas as pd
import requests
from tqdm import tqdm
from hyp3_sdk import HyP3
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

# -----------------------------
# INPUTS
# -----------------------------
CREDENTIAL_CSV = "usgs_credentials_sample.csv" #add csv with usgs login credentials. check format in data folder
PROJECT_NAME = "Namchi_interferogram_2016_Mar2026_INSAR_GAMMA" # replace with the project name

DOWNLOAD_DIR = Path("./OUTPUT/hyp3_insar_gamma_downloads")
LOG_DIR = Path("./OUTPUT/logs")

DOWNLOAD_DIR.mkdir(parents=True, exist_ok=True)
LOG_DIR.mkdir(parents=True, exist_ok=True)

LOG_FILE = LOG_DIR / f"download_hyp3_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"
SUMMARY_CSV = LOG_DIR / "download_hyp3_summary.csv"

MAX_RETRIES_PER_FILE = 5
CHUNK_SIZE = 1024 * 1024 * 8   # 8 MB

# -----------------------------
# LOGGER
# -----------------------------
logger = logging.getLogger("hyp3_download")
logger.handlers.clear()
logger.propagate = False
logger.setLevel(logging.INFO)

file_handler = logging.FileHandler(LOG_FILE)
file_handler.setFormatter(logging.Formatter("%(asctime)s | %(levelname)s | %(message)s"))
logger.addHandler(file_handler)

print("Starting HyP3 download")
print(f"Project name: {PROJECT_NAME}")
print(f"Download directory: {DOWNLOAD_DIR.resolve()}")

logger.info("Starting HyP3 download")
logger.info(f"Project name: {PROJECT_NAME}")
logger.info(f"Download directory: {DOWNLOAD_DIR.resolve()}")

# -----------------------------
# REQUEST SESSION WITH RETRY
# -----------------------------
session = requests.Session()

retry_strategy = Retry(
    total=5,
    backoff_factor=2,
    status_forcelist=[429, 500, 502, 503, 504],
    allowed_methods=["HEAD", "GET"],
)

adapter = HTTPAdapter(max_retries=retry_strategy)
session.mount("http://", adapter)
session.mount("https://", adapter)


def download_file_no_progress(url, output_path):
    """
    Download file silently with retry.
    Writes to .part first, then renames after successful completion.
    """

    output_path = Path(output_path)
    temp_path = output_path.with_suffix(output_path.suffix + ".part")

    # skip if final file already exists
    if output_path.exists() and output_path.stat().st_size > 0:
        return "SKIPPED_EXISTS"

    # remove old incomplete file
    if temp_path.exists():
        temp_path.unlink()

    for attempt in range(1, MAX_RETRIES_PER_FILE + 1):
        try:
            with session.get(url, stream=True, timeout=(30, 300)) as response:
                response.raise_for_status()

                with open(temp_path, "wb") as f:
                    for chunk in response.iter_content(chunk_size=CHUNK_SIZE):
                        if chunk:
                            f.write(chunk)

            if temp_path.exists() and temp_path.stat().st_size > 0:
                temp_path.rename(output_path)
                return "SUCCESS"

            raise RuntimeError("Downloaded file is empty.")

        except Exception as e:
            logger.warning(f"Attempt {attempt}/{MAX_RETRIES_PER_FILE} failed for {output_path.name}: {e}")

            if attempt < MAX_RETRIES_PER_FILE:
                time.sleep(10 * attempt)
            else:
                if temp_path.exists():
                    temp_path.unlink()
                raise e


# -----------------------------
# LOGIN
# -----------------------------
cred = pd.read_csv(CREDENTIAL_CSV).iloc[0]

hyp3 = HyP3(
    username=cred["username"],
    password=cred["password"]
)

# -----------------------------
# FIND JOBS
# -----------------------------
jobs = hyp3.find_jobs(name=PROJECT_NAME)

print(f"Total jobs found: {len(jobs)}")
logger.info(f"Total jobs found: {len(jobs)}")

succeeded_jobs = [job for job in jobs if job.status_code == "SUCCEEDED"]

print(f"Succeeded jobs: {len(succeeded_jobs)}")
logger.info(f"Succeeded jobs: {len(succeeded_jobs)}")

download_records = []

# -----------------------------
# DOWNLOAD
# -----------------------------
for i, job in enumerate(tqdm(succeeded_jobs, desc="Jobs", unit="job"), start=1):

    job_id = job.job_id
    job_name = job.name

    try:
        files = job.files

        if not files:
            raise RuntimeError("No downloadable files found for this job.")

        for file_info in files:
            filename = file_info["filename"]
            url = file_info["url"]

            output_path = DOWNLOAD_DIR / filename

            status = download_file_no_progress(url, output_path)

            record = {
                "index": i,
                "job_id": job_id,
                "job_name": job_name,
                "status_code": job.status_code,
                "filename": filename,
                "download_status": status,
                "file_path": str(output_path.resolve()),
                "error": "",
            }

            download_records.append(record)
            logger.info(f"{status} | {i}/{len(succeeded_jobs)} | {filename}")

    except Exception as e:
        record = {
            "index": i,
            "job_id": job_id,
            "job_name": job_name,
            "status_code": job.status_code,
            "filename": "",
            "download_status": "FAILED",
            "file_path": "",
            "error": str(e),
        }

        download_records.append(record)
        logger.error(f"FAILED | {i}/{len(succeeded_jobs)} | {job_id} | {e}")

    # save progress after every job
    pd.DataFrame(download_records).to_csv(SUMMARY_CSV, index=False)

print("\nDownload process completed.")
print(f"Files saved to: {DOWNLOAD_DIR.resolve()}")
print(f"Log file saved to: {LOG_FILE.resolve()}")
print(f"Summary CSV saved to: {SUMMARY_CSV.resolve()}")