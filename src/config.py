from pathlib import Path
import os
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / ".env")

DATABASE_URL = os.getenv("DATABASE_URL")
EXCEL_PATH = Path(os.getenv("EXCEL_PATH", "data/online_retail_II.xlsx"))
if not EXCEL_PATH.is_absolute():
    EXCEL_PATH = ROOT / EXCEL_PATH

OUTPUT_DIR = ROOT / "output"
OUTPUT_DIR.mkdir(exist_ok=True)
