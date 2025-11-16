import os
from fastapi import FastAPI
from dotenv import load_dotenv
from dropbox import Dropbox
import pandas as pd
from io import BytesIO

load_dotenv()

DROPBOX_TOKEN = os.getenv("DROPBOX_ACCESS_TOKEN")
FOLDER_PATH = os.getenv("DROPBOX_FOLDER")

app = FastAPI(title="Dropbox Excel Fetcher")

dbx = Dropbox(DROPBOX_TOKEN)

@app.get("/read-files")
async def read_files():
    try:
        result = dbx.files_list_folder(FOLDER_PATH)
        excel_files = [f for f in result.entries if f.name.endswith((".xlsx", ".xls"))]

        parsed_results = []
        for file in excel_files:
            metadata, response = dbx.files_download(file.path_lower)
            df = pd.read_excel(BytesIO(response.content))
            parsed_results.append({
                "filename": file.name,
                "data": df.to_dict(orient="records")
            })
        return {"files": parsed_results}
    except Exception as e:
        return {"error": str(e)}
