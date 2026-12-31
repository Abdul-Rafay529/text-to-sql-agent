import pandas as pd
import streamlit as st

from agent import build_graph

st.title("Ask your sales database")
question = st.text_input("Question", "Total revenue by city")
if st.button("Ask"):
    result = build_graph().invoke({"question": question, "db_path": "shop.db"})
    st.code(result["sql"], language="sql")
    if result["error"]:
        st.error(result["error"])
    else:
        df = pd.DataFrame(result["rows"], columns=result["columns"])
        st.dataframe(df)
        if df.shape[1] == 2 and len(df) > 1 and pd.api.types.is_numeric_dtype(df.iloc[:, 1]):
            st.bar_chart(df.set_index(df.columns[0]))
    st.caption("Check the SQL before relying on the answer.")
