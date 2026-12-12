# MR Intelligence — Phase 2 Starter

## 1. Requirements
- Windows computer
- Python 3.10 or later
- Visual Studio Code
- Internet connection for the initial package installation

## 2. Setup in VS Code

1. Extract this ZIP file to a folder, for example `C:\MR_Intelligence`.
2. Open VS Code.
3. Select **File > Open Folder** and choose `MR_Intelligence`.
4. Open **Terminal > New Terminal**.
5. Create a virtual environment:

   ```powershell
   py -m venv .venv
   ```

6. Activate it in PowerShell:

   ```powershell
   .\.venv\Scripts\Activate.ps1
   ```

   If PowerShell blocks activation, use Command Prompt in VS Code and run:

   ```cmd
   .venv\Scripts\activate.bat
   ```

7. Install the libraries:

   ```powershell
   python -m pip install --upgrade pip
   pip install -r requirements.txt
   ```

8. Start the app:

   ```powershell
   python -m streamlit run app.py
   ```

9. Streamlit should open the app in your browser. If it does not, open the
   `Local URL` shown in the terminal (normally `http://localhost:8501`).

## 3. First test

Use the `MR_Smartphone_Research_Demo.xlsx` workbook created for this project.
Upload it and test these worksheets:

- `Tabulations`
- `Cross_Tabs`
- `Respondent_Data`
- `Questionnaire`
- `Codebook`

Also test the individual CSV files from the Phase 1 dataset pack.

## 4. What this module currently does

- Accepts `.xlsx`, `.xls`, and `.csv`.
- Lists Excel worksheets and lets the user select one.
- Previews uploaded data.
- Reports row/column counts, missing cells, blank rows/columns and duplicate rows.
- Profiles data types and unique values.
- Allows the selected data to be downloaded as CSV.

## 5. Current limitations

This is the first ingestion milestone, not the completed MR application.
It does not yet:
- Automatically identify all market research question structures.
- Validate sample bases and percentage totals.
- Interpret multiple-response conventions in every client format.
- Generate charts or AI-written inferences.
- Generate PowerPoint reports.

Those features will be added in later phases.

## 6. Troubleshooting

- If `py` is not recognized, install Python from the official Python website and
  select **Add Python to PATH** during installation.
- If `streamlit` is not recognized, use `python -m streamlit run app.py`.
- If a library is missing, confirm that `.venv` is activated and run
  `pip install -r requirements.txt` again.
- If Excel reading fails, confirm that the file is not password-protected and
  is a valid `.xlsx` or `.xls` workbook.
