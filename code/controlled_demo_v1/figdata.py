"""Helper: save the exact data behind a figure as an Excel file next to the PNG.

Rule (Mahdi, 18 Nov 2026): every figure must have an Excel file with the data needed to redraw it.
File name: <figure name>_data.xlsx, same folder as the PNG. Sheet 'README' says what each sheet holds.
"""
import os, datetime
import pandas as pd


def save(png_path, sheets, script, description, how_to_redraw=""):
    """png_path: full path of the figure; sheets: dict {sheet name: DataFrame}; script: file that made the figure."""
    out = os.path.splitext(png_path)[0] + "_data.xlsx"
    info = [("Figure file", os.path.basename(png_path)),
            ("Made by script", script),
            ("Data written", datetime.date.today().isoformat()),
            ("What the figure shows", description),
            ("How to redraw", how_to_redraw or "Use the data sheets as they are; each sheet is one panel or series.")]
    info += [(f"Sheet '{k}'", f"{len(v)} rows x {v.shape[1]} columns") for k, v in sheets.items()]
    with pd.ExcelWriter(out, engine="openpyxl") as w:
        pd.DataFrame(info, columns=["Item", "Value"]).to_excel(w, sheet_name="README", index=False)
        for name, df in sheets.items():
            df.to_excel(w, sheet_name=name[:31], index=False)
    return out
