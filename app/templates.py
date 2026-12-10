from pathlib import Path
from fastapi.templating import Jinja2Templates


TEMPALTE_DIR = Path(__file__).resolve().parent.parent / "templates"
templates = (Jinja2Templates(directory=TEMPALTE_DIR))