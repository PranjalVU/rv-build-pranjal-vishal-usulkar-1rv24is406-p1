# How to run

From the repository folder, run `streamlit run app.py`. Open `http://localhost:8501`.

# My first prompt

Tool: Copilot in VS Code (Copilot SDK).

```text
# P1. Failed delivery triage

Data files in this folder: `p1_delivery_attempts.csv`

Our hubs log every delivery attempt. Some shipments fail because the customer is unreachable, the address is wrong, the customer refuses the parcel, or it arrives damaged. Each evening, the operations team needs to know what to do next with every shipment that isn't delivered yet.

Build a small web app that reads the attempts file and decides the next action for each shipment: **retry tomorrow**, **return to seller**, or **escalate to support**. A shipment can be retried at most 3 times. Damaged parcels go to support. Refused parcels go back to the seller. The app must show the decision and reason for each shipment in the browser, with a filter by hub.

## Rules

- You have **1 hour**. Any language, any AI tool.
- Your solution must **open in a browser** at a local URL. Streamlit or plain Flask are good options, but any stack is fine. One plain page with a table is enough. No marks for styling.
- Data files must load from your repo folder, not from fixed paths on your laptop.
- Create a **public GitHub repo** named `rv-build-<your-name>-<student-id>-p1` and submit its link through the form shared with you **by the end of the build window**. Commits after the window ends do not count.
- Commit as you go: at least **3 commits**, not one upload at the end.
- This problem is **deliberately incomplete**. Assumptions must be **yours, not the AI's**. AI may implement, it may not decide.
- **Declare first:** your FIRST commit must be an `ASSUMPTIONS.md` file listing the calls you are making on the open points you spotted, nothing else. Code in the first commit voids the declaration.
- Your `SUBMIT.md` must have five short sections: **How to run** (one command plus the exact URL), **My first prompt** (exact words plus tool name), **Assumptions I made**, **One thing the AI got wrong and how I caught it**, **One bug I hit and how I fixed it**, **What I would do with more time**.
- Only calls naming real row IDs score. Generic lines like assumed clean data score zero.

## Words you need

- **Shipment:** one parcel being delivered to a customer. `shipment_id` is its unique ID.
- **Hub:** a local warehouse that riders start their deliveries from.
- **Rider:** the person who delivers the parcel.
```

# Assumptions I made

SF2001 has four failed attempts, so its three retries are exhausted and it escalates. SF1007 has three failed attempts, so it retries tomorrow. SF1017 uses its latest reason (DAMAGED); SF2002 is complete because it has a DELIVERED record; SF1001's exact duplicate counts once; SF2004's outcome is normalized; SF2006 escalates; and SF2005 appears under Unknown hub. The complete row-specific calls are in `ASSUMPTIONS.md`.

# One thing the AI got wrong and how I caught it

The AI initially accepted immediate escalation for unreachable/address failures, which made retrying impossible. I checked that against the three-retry requirement and chose retry-until-limit instead.

# One bug I hit and how I fixed it

My first SF2001 test expected a retry because I miscounted its rows. The test failed; I checked the CSV, found four failed attempts, corrected the assumption and test, and confirmed it now escalates.

# What I would do with more time

Add a dashboard summary and test the rendered page across multiple hubs and malformed files.
