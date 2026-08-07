import streamlit as st

from config import (
    load_runtime_config,
    load_runtime_status,
    save_runtime_config,
)


st.set_page_config(
    page_title="Pipeline Admin",
    page_icon="🔄",
    layout="wide",
)


st.title("PostgreSQL to ClickHouse Pipeline")
st.caption("Admin dashboard for monitoring and runtime configuration")


runtime_config = load_runtime_config()


with st.form("runtime_config_form"):
    st.subheader("Runtime Settings")

    batch_size = st.number_input(
        "Batch size",
        min_value=1,
        max_value=100000,
        value=runtime_config["batch_size"],
        step=100,
    )

    interval_seconds = st.number_input(
        "Execution interval in seconds",
        min_value=1,
        max_value=86400,
        value=runtime_config["interval_seconds"],
        step=1,
    )

    paused = st.checkbox(
        "Pause pipeline",
        value=runtime_config["paused"],
    )

    submitted = st.form_submit_button("Save settings")

    if submitted:
        save_runtime_config(
            {
                "batch_size": int(batch_size),
                "interval_seconds": int(interval_seconds),
                "paused": paused,
            }
        )

        st.success("Runtime settings saved.")


st.divider()


@st.fragment(run_every="2s")
def show_pipeline_status():
    status = load_runtime_status()

    st.subheader("Pipeline Status")

    state = status["state"]

    if state == "success":
        st.success("Pipeline is running successfully.")

    elif state == "failed":
        st.error("Pipeline execution failed.")

    elif state == "paused":
        st.warning("Pipeline is paused.")

    elif state == "running":
        st.info("Pipeline is currently processing a batch.")

    else:
        st.info("Pipeline is idle.")

    column1, column2, column3, column4 = st.columns(4)

    column1.metric(
        "Last audit ID",
        status["last_audit_id"],
    )

    column2.metric(
        "Extracted records",
        status["extracted_records"],
    )

    column3.metric(
        "Loaded records",
        status["loaded_records"],
    )

    column4.metric(
        "Duration",
        f'{status["duration_seconds"]} s',
    )

    st.write("Last run:", status["last_run"] or "Not executed yet")

    if status["last_error"]:
        st.error(status["last_error"])


show_pipeline_status()