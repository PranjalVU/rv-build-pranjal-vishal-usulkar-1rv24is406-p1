from pathlib import Path

import pandas as pd
import streamlit as st


DATA_FILE = Path(__file__).with_name("p1_delivery_attempts.csv")
REQUIRED_COLUMNS = {"shipment_id", "attempted_at", "outcome", "hub"}
MAX_RETRIES = 3
RETRYABLE_OUTCOMES = {"CUSTOMER_UNREACHABLE", "ADDRESS_ISSUE"}


def load_attempts(file_path=DATA_FILE):
    attempts = pd.read_csv(file_path, dtype=str, keep_default_na=False)
    missing_columns = REQUIRED_COLUMNS.difference(attempts.columns)
    if missing_columns:
        raise ValueError(
            f"CSV is missing columns: {', '.join(sorted(missing_columns))}"
        )

    attempts = attempts.copy()
    attempts["shipment_id"] = attempts["shipment_id"].str.strip()
    attempts["hub"] = attempts["hub"].str.strip()
    attempts["outcome"] = (
        attempts["outcome"]
        .str.strip()
        .str.upper()
        .str.replace(r"\s+", "_", regex=True)
    )

    if attempts["shipment_id"].eq("").any():
        raise ValueError("CSV contains an empty shipment_id")

    try:
        attempts["attempted_at"] = pd.to_datetime(
            attempts["attempted_at"], format="%Y-%m-%d %H:%M", errors="raise"
        )
    except ValueError as error:
        raise ValueError(f"Invalid attempted_at timestamp: {error}") from error

    return attempts.drop_duplicates().reset_index(drop=True)


def decide_shipments(attempts):
    decisions = []
    for shipment_id, history in attempts.groupby("shipment_id", sort=True):
        history = history.sort_values("attempted_at", kind="stable")
        if history["outcome"].eq("DELIVERED").any():
            continue

        latest = history.iloc[-1]
        outcome = latest["outcome"]
        attempt_count = len(history)
        retries_used = max(attempt_count - 1, 0)

        if outcome == "DAMAGED":
            action = "Escalate to support"
            reason = "Latest attempt was damaged; support review is required."
        elif outcome == "REFUSED":
            action = "Return to seller"
            reason = "Latest attempt was refused; return the parcel to the seller."
        elif outcome in RETRYABLE_OUTCOMES and retries_used < MAX_RETRIES:
            action = "Retry tomorrow"
            reason = (
                f"Latest attempt: {outcome.replace('_', ' ').lower()}; "
                f"{attempt_count} failed attempts and {retries_used} retries used."
            )
        elif outcome in RETRYABLE_OUTCOMES:
            action = "Escalate to support"
            reason = (
                f"{MAX_RETRIES} retries have been used across {attempt_count} "
                "failed attempts; support review is required."
            )
        else:
            action = "Escalate to support"
            reason = f"Unrecognized outcome '{outcome}'; support review is required."

        decisions.append(
            {
                "shipment_id": shipment_id,
                "hub": latest["hub"] or "Unknown hub",
                "latest_outcome": outcome,
                "failed_attempts": attempt_count,
                "decision": action,
                "reason": reason,
            }
        )

    return pd.DataFrame(
        decisions,
        columns=[
            "shipment_id",
            "hub",
            "latest_outcome",
            "failed_attempts",
            "decision",
            "reason",
        ],
    )


def main():
    st.set_page_config(page_title="Failed Delivery Triage")
    st.title("Failed Delivery Triage")
    st.caption("Next action for each shipment that has not been delivered.")

    try:
        attempts = load_attempts()
        decisions = decide_shipments(attempts)
    except (OSError, ValueError) as error:
        st.error(f"Could not load delivery attempts: {error}")
        return

    hubs = ["All hubs"] + sorted(decisions["hub"].unique().tolist())
    selected_hub = st.selectbox("Filter by hub", hubs)
    if selected_hub != "All hubs":
        decisions = decisions[decisions["hub"] == selected_hub]

    st.dataframe(decisions, hide_index=True, use_container_width=True)


if __name__ == "__main__":
    main()
