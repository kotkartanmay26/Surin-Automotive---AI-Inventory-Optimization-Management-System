# SURIN ONE

SURIN ONE is an existing Streamlit inventory analytics application for Surin Automotive. It includes inventory KPIs, data upload and validation, cleaning, EDA, inventory analysis, reports, DRL analysis, product search, and persistent product status history. Several manufacturing workflows shown in the navigation are not implemented yet; see **Current scope** below.

## Run locally on Windows

The repository includes a Python virtual environment at `.venv`. From PowerShell in this folder:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run dashboard/app.py
```

Or double-click `run_dashboard.bat`. Open <http://localhost:8501> and sign in with the credentials configured in `.streamlit/secrets.toml`. The dashboard loads the reviewed workbook in `data/` on first run. A processed upload takes precedence; generated cleaning outputs are also used when present.

## Configure login

The app reads Streamlit secrets first and falls back to these environment variables when the secret values are unset:

- `auth_username`
- `auth_password`

For local use, copy `.streamlit/secrets.toml.example` to `.streamlit/secrets.toml` and replace both example values with your own. Keep the real file private; it is ignored by Git. The app compares usernames without surrounding whitespace and compares passwords exactly.

For Streamlit Community Cloud, deploy this repository with `dashboard/app.py` as the main file. In **App settings → Secrets**, add:

```toml
auth_username = "your-admin-username"
auth_password = "use-a-long-unique-password"
```

Do not commit real credentials or put them in source code. The local secrets file is not used by the hosted deployment; configure hosted secrets in the app settings.

## Data and persistence

- The source demo workbook is `data/Surin_Automotive_DRL_Demo_Dataset_550_Rows.xlsx` (550 source rows).
- Cleaned outputs and reports are written under `results/` and ignored by Git.
- Dashboard uploads are kept under `dashboard/uploads/` and ignored by Git.
- Product tracking history is stored at `data/surin_one/product_status_history.csv` and ignored by Git. Back it up separately if those updates matter; an ephemeral cloud filesystem may not retain them across redeployments.
- The application does not replace the source workbook during startup.

## Current scope

The implemented application is the inventory analytics and product status tracking project in this repository. Manufacturing stage tracking, quality management, maintenance, supplier, dispatch, and finance pages currently show an “under development” view. The attached product requirements describe intended work, not features that are already implemented. Do not present those pages as working workflows until they are built and verified.

## GitHub deployment

1. Review `git status` and confirm no secrets, private workbooks, or runtime history are staged.
2. Commit the reviewed source changes and push the branch to the connected GitHub repository.
3. For Streamlit Community Cloud, select that repository and branch, set the main file to `dashboard/app.py`, and add the secrets above in the app settings.
4. After deployment, verify login and confirm the deployed app can read the included demo workbook.

## Project areas

- `dashboard/`: Streamlit application and product tracking UI
- `src/`: validation, preprocessing, and EDA pipeline
- `data/`: reviewed demo workbook and ignored runtime tracking history
- `results/`: generated cleaning and analysis outputs
- `react-native-practicals/`: separate React Native practicals project
