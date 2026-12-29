import io

import pandas as pd
import streamlit as st

from gap_tracker import THRESHOLD, score

st.title("Learning Gap Tracker")
st.caption("Use roll codes, not names. On a public demo, upload made-up data only.")


def load(label, sample):
    up = st.file_uploader(label, type="csv")
    source = io.BytesIO(up.getvalue()) if up else sample
    df = pd.read_csv(source, dtype=str, encoding="utf-8-sig").fillna("")
    df.columns = df.columns.str.strip()
    return [{k: v.strip() for k, v in row.items()} for row in df.to_dict("records")]


try:
    questions = load("Questions and answer key (sample shown until you upload)", "questions.csv")
    responses = load("Student responses (sample shown until you upload)", "quiz1.csv")
    table = pd.DataFrame(score(questions, responses)).T.round(1)
except SystemExit as e:
    st.error(str(e))
    st.stop()
except (KeyError, ValueError):
    st.error("Check the column names in your CSV files.")
    st.stop()

st.subheader("Class average by topic (%)")
st.bar_chart(table.mean())
st.subheader("Students needing support")
table["needs support in"] = [", ".join(t for t in r.index if r[t] < THRESHOLD)
                             for _, r in table.iterrows()]
st.dataframe(table)
st.download_button("Download report", table.to_csv(index_label="roll_code"),
                   "student_report.csv", "text/csv")
