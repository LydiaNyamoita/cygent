# # # app/streamlit_app.py
# # import os
# # import json
# # import sqlite3
# # from pathlib import Path
# # from datetime import datetime, timedelta
# # from typing import List

# # import pandas as pd
# # import streamlit as st

# # # ----------------------------
# # # Config & helpers
# # # ----------------------------
# # # Allow override with env var CYBER_DB_PATH; otherwise default to repo /data/cyber_agent.db
# # DEFAULT_DB = Path(__file__).resolve().parents[1] / "data" / "cyber_agent.db"
# # DB_PATH = Path(os.environ.get("CYBER_DB_PATH", str(DEFAULT_DB)))

# # st.set_page_config(page_title="CyberEngineAAgent — Analytics", layout="wide")
# # st.title("🔐 CyberEngineAAgent — Analytics Dashboard")
# # st.caption(f"Database: `{DB_PATH}`")

# # def _connect() -> sqlite3.Connection:
# #     if not DB_PATH.exists():
# #         st.error(
# #             f"Database not found at `{DB_PATH}`.\n\n"
# #             f"Start the backend once to initialize tables:\n\n"
# #             f"  uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload\n\n"
# #             f"Or set an explicit path via environment variable:\n"
# #             f"  export CYBER_DB_PATH=/full/path/to/cyber_agent.db"
# #         )
# #         st.stop()
# #     return sqlite3.connect(DB_PATH)

# # def _table_exists(conn: sqlite3.Connection, name: str) -> bool:
# #     try:
# #         cur = conn.cursor()
# #         cur.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name=? LIMIT 1", (name,))
# #         return cur.fetchone() is not None
# #     except Exception:
# #         return False



# # @st.cache_data(show_spinner=False)
# # def list_tables() -> List[str]:
# #     conn = _connect()
# #     try:
# #         rows = pd.read_sql_query(
# #             "SELECT name FROM sqlite_master WHERE type='table' ORDER BY name", conn
# #         )
# #         return rows["name"].tolist()
# #     finally:
# #         conn.close()

# # def _parse_ts(df: pd.DataFrame) -> pd.DataFrame:
# #     if "timestamp" in df.columns:
# #         df["timestamp"] = pd.to_datetime(df["timestamp"], errors="coerce")
# #         df["date"] = df["timestamp"].dt.date
# #     return df

# # @st.cache_data(show_spinner=False)
# # def load_table(name: str) -> pd.DataFrame:
# #     conn = _connect()
# #     try:
# #         if not _table_exists(conn, name):
# #             return pd.DataFrame()
# #         df = pd.read_sql_query(f"SELECT * FROM {name}", conn)
# #         return _parse_ts(df)
# #     finally:
# #         conn.close()

# # def json_loads_safe(s):
# #     """Handle payloads that may be JSON strings or already dict-like."""
# #     if s is None or s == "":
# #         return {}
# #     if isinstance(s, (dict, list)):
# #         return s
# #     try:
# #         return json.loads(s)
# #     except Exception:
# #         return {"raw": str(s)}

# # # ----------------------------
# # # Load data
# # # ----------------------------
# # tables = list_tables()
# # with st.expander("📋 Available tables", expanded=False):
# #     if tables:
# #         st.write(", ".join(tables))
# #     else:
# #         st.info("No tables found yet. Start the backend to initialise the database schema.")

# # url_checks = load_table("url_checks")
# # nudge_log = load_table("nudge_log")
# # events = load_table("events")

# # # ----------------------------
# # # Global filters
# # # ----------------------------
# # # Determine default date range from whichever tables have data
# # candidates = []
# # for df in (url_checks, nudge_log, events):
# #     if not df.empty and "timestamp" in df.columns:
# #         candidates += [df["timestamp"].min(), df["timestamp"].max()]

# # if candidates:
# #     default_start = min(candidates).date()
# #     default_end = max(candidates).date()
# # else:
# #     default_end = datetime.today().date()
# #     default_start = (datetime.today() - timedelta(days=30)).date()

# # colA, colB, colC, colD = st.columns([2, 2, 2, 2])
# # with colA:
# #     date_range = st.date_input(
# #         "Date Range",
# #         value=(default_start, default_end),
# #         help="Filters all charts and tables below.",
# #     )
# # with colB:
# #     user_filter = st.text_input("User ID contains", value="", placeholder="e.g. alex01")
# # with colC:
# #     risk_opts = (
# #         sorted(url_checks["risk"].dropna().astype(str).str.lower().unique().tolist())
# #         if not url_checks.empty and "risk" in url_checks.columns
# #         else []
# #     )
# #     risk_select = st.multiselect("URL Risk", options=risk_opts, default=risk_opts)
# # with colD:
# #     ev_types = (
# #         sorted(events["event_type"].dropna().astype(str).unique().tolist())
# #         if not events.empty and "event_type" in events.columns
# #         else []
# #     )
# #     event_types = st.multiselect("Event Types", options=ev_types, default=ev_types)

# # date_start = pd.to_datetime(str(date_range[0]))
# # date_end = pd.to_datetime(str(date_range[1])) + pd.Timedelta(days=1) - pd.Timedelta(seconds=1)

# # def apply_filters(df: pd.DataFrame, by_user=True) -> pd.DataFrame:
# #     if df.empty:
# #         return df
# #     out = df.copy()
# #     if "timestamp" in out.columns:
# #         out = out[(out["timestamp"] >= date_start) & (out["timestamp"] <= date_end)]
# #     if by_user and user_filter.strip() and "user_id" in out.columns:
# #         out = out[out["user_id"].fillna("").str.contains(user_filter.strip(), case=False, na=False)]
# #     return out

# # uc_f = apply_filters(url_checks)
# # if not uc_f.empty and "risk" in uc_f.columns and risk_select:
# #     uc_f = uc_f[uc_f["risk"].astype(str).str.lower().isin([r.lower() for r in risk_select])]

# # nl_f = apply_filters(nudge_log)
# # ev_f = apply_filters(events, by_user=True)
# # if not ev_f.empty and "event_type" in ev_f.columns and event_types:
# #     ev_f = ev_f[ev_f["event_type"].isin(event_types)]

# # # ----------------------------
# # # KPIs
# # # ----------------------------
# # st.subheader("Key Metrics")
# # k1, k2, k3, k4, k5 = st.columns(5)

# # total_url_checks = int(uc_f.shape[0]) if not uc_f.empty else 0
# # high_risk = int(uc_f[uc_f["risk"].astype(str).str.lower() == "high"].shape[0]) if total_url_checks else 0
# # med_risk = int(uc_f[uc_f["risk"].astype(str).str.lower() == "medium"].shape[0]) if total_url_checks else 0
# # low_risk = int(uc_f[uc_f["risk"].astype(str).str.lower() == "low"].shape[0]) if total_url_checks else 0
# # unique_users = uc_f["user_id"].nunique() if ("user_id" in uc_f.columns and not uc_f.empty) else 0

# # # Password checks (from events payload)
# # pw_ev = ev_f[ev_f["event_type"] == "password_check"].copy() if not ev_f.empty else pd.DataFrame()
# # reuse_rate = 0.0
# # if not pw_ev.empty and "payload" in pw_ev.columns:
# #     payload_df = pw_ev["payload"].apply(json_loads_safe).apply(pd.Series)
# #     if "reused" in payload_df.columns:
# #         reused_count = int(payload_df["reused"].fillna(False).astype(bool).sum())
# #         # reused_count = int(
# #         # payload_df["reused"]
# #         # .infer_objects(copy=False)
# #         # .fillna(False)
# #         # .astype(bool)
# #         # .sum())
# #         total_pw = int(payload_df.shape[0])
# #         reuse_rate = (reused_count / total_pw * 100.0) if total_pw else 0.0

# # k1.metric("Total URL Checks", f"{total_url_checks:,}")
# # pct_high = (high_risk / total_url_checks * 100) if total_url_checks else 0
# # k2.metric("High-Risk URLs", f"{high_risk:,}", f"{pct_high:.1f}% of checks")
# # k3.metric("Medium-Risk URLs", f"{med_risk:,}")
# # k4.metric("Unique Users (by checks)", f"{unique_users:,}")
# # k5.metric("Password Reuse Rate", f"{reuse_rate:.1f}%")

# # # ----------------------------
# # # Trends
# # # ----------------------------
# # st.subheader("Trends")

# # # URL checks by day & risk (stacked area)
# # if not uc_f.empty and "risk" in uc_f.columns:
# #     df_day_risk = (
# #         uc_f.assign(day=uc_f["timestamp"].dt.date, Risk=uc_f["risk"].astype(str).str.title())
# #             .groupby(["day", "Risk"], as_index=False)
# #             .size()
# #             .rename(columns={"size": "count"})
# #     )
# #     st.write("**URL Checks by Day (stacked by Risk)**")
# #     st.area_chart(
# #         df_day_risk.pivot(index="day", columns="Risk", values="count").fillna(0).sort_index()
# #     )
# # else:
# #     st.info("No URL checks to visualise (table missing or filters exclude all rows).")

# # # Events by day (line)
# # if not ev_f.empty and "event_type" in ev_f.columns:
# #     df_ev = (
# #         ev_f.assign(day=ev_f["timestamp"].dt.date)
# #             .groupby(["day", "event_type"], as_index=False)
# #             .size()
# #             .rename(columns={"size": "count", "event_type": "Event"})
# #     )
# #     st.write("**Events by Day**")
# #     st.line_chart(
# #         df_ev.pivot(index="day", columns="Event", values="count").fillna(0).sort_index()
# #     )
# # else:
# #     st.info("No events to visualise (table missing or filters exclude all rows).")

# # # Phishing decision outcomes over time
# # st.subheader("Phishing Decisions Over Time")
# # decisions = ev_f[ev_f.get("event_type") == "phishing_decision"].copy() if not ev_f.empty else pd.DataFrame()
# # if not decisions.empty:
# #     payload_norm = decisions["payload"].apply(json_loads_safe).apply(pd.Series)
# #     # merge normalized fields back
# #     dec = pd.concat([decisions.reset_index(drop=True), payload_norm], axis=1)
# #     dec["day"] = dec["timestamp"].dt.date
# #     if "decision" in dec.columns:
# #         g = dec.groupby(["day", "decision"], as_index=False).size().rename(columns={"size": "count"})
# #         st.area_chart(g.pivot(index="day", columns="decision", values="count").fillna(0).sort_index())
# #     else:
# #         st.info("No 'decision' field found inside phishing_decision payloads.")
# # else:
# #     st.info("No phishing decisions logged yet.")

# # # Per-user risk trend (share of 'high' by day)
# # st.subheader("Per-User Risk Trend (share of HIGH per day)")
# # if not uc_f.empty and "risk" in uc_f.columns and "user_id" in uc_f.columns:
# #     last30 = uc_f[uc_f["timestamp"] >= (pd.Timestamp.today() - pd.Timedelta(days=30))]
# #     if not last30.empty:
# #         dfu = (
# #             last30.assign(day=last30["timestamp"].dt.date,
# #                           is_high=last30["risk"].astype(str).str.lower().eq("high").astype(int))
# #                   .groupby(["user_id", "day"], as_index=False)["is_high"].mean()
# #                   .rename(columns={"is_high": "high_rate"})
# #         )
# #         # Wide format: each user's high_rate series
# #         pivot = dfu.pivot(index="day", columns="user_id", values="high_rate").fillna(0).sort_index()
# #         st.line_chart(pivot)
# #     else:
# #         st.info("No URL checks in the last 30 days.")
# # else:
# #     st.info("Insufficient columns to compute per-user risk trend.")

# # # Password hygiene trend (reuse vs unique by day)
# # st.subheader("Password Hygiene Over Time")
# # if not pw_ev.empty:
# #     payload_df = pw_ev["payload"].apply(json_loads_safe).apply(pd.Series)
# #     if "reused" in payload_df.columns:
# #         pw_ev2 = pd.concat([pw_ev.reset_index(drop=True), payload_df[["reused"]]], axis=1)
# #         pw_ev2["reused"] = pw_ev2["reused"].fillna(False).astype(bool)
# #         # pw_ev2["reused"] = (pw_ev2["reused"]
# #         # .infer_objects(copy=False)
# #         # .fillna(False)
# #         # .astype(bool))
# #         pw_ev2["day"] = pw_ev2["timestamp"].dt.date
# #         pw_daily = pw_ev2.groupby(["day", "reused"], as_index=False).size().rename(columns={"size": "count"})
# #         pw_pivot = pw_daily.pivot(index="day", columns="reused", values="count").fillna(0).sort_index()
# #         pw_pivot = pw_pivot.rename(columns={True: "Reused", False: "Unique"})
# #         st.area_chart(pw_pivot)
# #     else:
# #         st.info("Password payloads do not include a 'reused' field.")
# # else:
# #     st.info("No password check events to visualise.")

# # # ----------------------------
# # # Nudges & Behaviors
# # # ----------------------------
# # st.subheader("Nudges & Behaviors")
# # if not nudge_log.empty and "behavior" in nudge_log.columns:
# #     nl_filtered = apply_filters(nudge_log)
# #     if not nl_filtered.empty:
# #         top_behaviors = (
# #             nl_filtered.groupby("behavior", as_index=False)
# #                        .size()
# #                        .rename(columns={"size": "count", "behavior": "Behavior"})
# #                        .sort_values("count", ascending=False)
# #                        .head(10)
# #         )
# #         c1, c2 = st.columns([2, 3])
# #         with c1:
# #             st.write("**Top Behaviors Triggering Nudges**")
# #             st.dataframe(top_behaviors, use_container_width=True)
# #         with c2:
# #             st.bar_chart(top_behaviors.set_index("Behavior")["count"])
# #     else:
# #         st.info("No nudge data in the selected filter window.")
# # else:
# #     st.info("No nudge data to show (table missing or empty).")




# # # ----------------------------
# # # Detail tables & exports
# # # ----------------------------
# # st.subheader("Detail Tables")
# # tab1, tab2, tab3, tab4, tab5 = st.tabs(["URL Checks", "Nudges", "Events", "Decisions", "Passwords"])

# # with tab1:
# #     if not uc_f.empty:
# #         cols = [c for c in ["timestamp", "user_id", "url", "risk", "message"] if c in uc_f.columns]
# #         st.dataframe(uc_f[cols].sort_values("timestamp", ascending=False), use_container_width=True, height=360)
# #         st.download_button(
# #             "Download URL Checks (CSV)",
# #             data=uc_f.to_csv(index=False).encode("utf-8"),
# #             file_name="url_checks_filtered.csv",
# #             mime="text/csv",
# #             use_container_width=True,
# #         )
# #     else:
# #         st.write("No data to show.")

# # with tab2:
# #     if not nl_f.empty:
# #         cols = [c for c in ["timestamp", "user_id", "behavior", "nudge"] if c in nl_f.columns]
# #         st.dataframe(nl_f[cols].sort_values("timestamp", ascending=False), use_container_width=True, height=360)
# #         st.download_button(
# #             "Download Nudges (CSV)",
# #             data=nl_f.to_csv(index=False).encode("utf-8"),
# #             file_name="nudge_log_filtered.csv",
# #             mime="text/csv",
# #             use_container_width=True,
# #         )
# #     else:
# #         st.write("No data to show.")

# # with tab3:
# #     if not ev_f.empty:
# #         cols = [c for c in ["timestamp", "event_type", "user_id", "payload"] if c in ev_f.columns]
# #         st.dataframe(ev_f[cols].sort_values("timestamp", ascending=False), use_container_width=True, height=360)
# #         st.download_button(
# #             "Download Events (CSV)",
# #             data=ev_f.to_csv(index=False).encode("utf-8"),
# #             file_name="events_filtered.csv",
# #             mime="text/csv",
# #             use_container_width=True,
# #         )
# #     else:
# #         st.write("No data to show.")

# # with tab4:
# #     if not decisions.empty:
# #         # Show normalized decisions for convenience
# #         payload_norm = decisions["payload"].apply(json_loads_safe).apply(pd.Series)
# #         dec_tbl = pd.concat([decisions.reset_index(drop=True), payload_norm], axis=1)
# #         keep = [c for c in ["timestamp", "user_id", "url", "decision", "nudge_id", "latency_ms", "client"] if c in dec_tbl.columns]
# #         st.dataframe(dec_tbl[keep].sort_values("timestamp", ascending=False), use_container_width=True, height=360)
# #         st.download_button(
# #             "Download Decisions (CSV)",
# #             data=dec_tbl.to_csv(index=False).encode("utf-8"),
# #             file_name="decisions_filtered.csv",
# #             mime="text/csv",
# #             use_container_width=True,
# #         )
# #     else:
# #         st.write("No decisions recorded in the selected window.")

# # with tab5:
# #     pw = load_table("password_checks")
# #     if not pw.empty:
# #         cols = [c for c in ["timestamp","user_id","verdict","reused","score","length","classes","entropy"] if c in pw.columns]
# #         st.dataframe(
# #             pw[cols].sort_values("timestamp", ascending=False),
# #             use_container_width=True,
# #             height=360
# #         )
# #         st.download_button(
# #             "Download Password Checks (CSV)",
# #             data=pw.to_csv(index=False).encode("utf-8"),
# #             file_name="password_checks.csv",
# #             mime="text/csv",
# #             use_container_width=True,
# #         )
# #     else:
# #         st.write("No password checks yet.")

# # st.caption("© CyberEngineAAgent — Analytics from data/cyber_agent.db")


# # app/streamlit_app.py
# import os
# import json
# import sqlite3
# from pathlib import Path
# from datetime import datetime, timedelta
# from typing import List

# import pandas as pd
# import streamlit as st

# # (optional) adopt pandas' future behavior to avoid silent downcasting
# # pd.set_option("future.no_silent_downcasting", True)

# # ----------------------------
# # Config & helpers
# # ----------------------------
# # Allow override with env var CYBER_DB_PATH; otherwise default to repo /data/cyber_agent.db
# DEFAULT_DB = Path(__file__).resolve().parents[1] / "data" / "cyber_agent.db"
# DB_PATH = Path(os.environ.get("CYBER_DB_PATH", str(DEFAULT_DB)))

# st.set_page_config(page_title="CyberEngineAAgent — Analytics", layout="wide")
# st.title("🔐 CyberEngineAAgent — Analytics Dashboard")
# st.caption(f"Database: `{DB_PATH}`")

# def _connect() -> sqlite3.Connection:
#     if not DB_PATH.exists():
#         st.error(
#             f"Database not found at `{DB_PATH}`.\n\n"
#             f"Start the backend once to initialize tables:\n\n"
#             f"  uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload\n\n"
#             f"Or set an explicit path via environment variable:\n"
#             f"  export CYBER_DB_PATH=/full/path/to/cyber_agent.db"
#         )
#         st.stop()
#     return sqlite3.connect(DB_PATH)

# def _table_exists(conn: sqlite3.Connection, name: str) -> bool:
#     try:
#         cur = conn.cursor()
#         cur.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name=? LIMIT 1", (name,))
#         return cur.fetchone() is not None
#     except Exception:
#         return False

# @st.cache_data(show_spinner=False)
# def list_tables() -> List[str]:
#     conn = _connect()
#     try:
#         rows = pd.read_sql_query(
#             "SELECT name FROM sqlite_master WHERE type='table' ORDER BY name", conn
#         )
#         return rows["name"].tolist()
#     finally:
#         conn.close()

# def _parse_ts(df: pd.DataFrame) -> pd.DataFrame:
#     if "timestamp" in df.columns:
#         df["timestamp"] = pd.to_datetime(df["timestamp"], errors="coerce")
#         df["date"] = df["timestamp"].dt.date
#     return df

# @st.cache_data(show_spinner=False)
# def load_table(name: str) -> pd.DataFrame:
#     conn = _connect()
#     try:
#         if not _table_exists(conn, name):
#             return pd.DataFrame()
#         df = pd.read_sql_query(f"SELECT * FROM {name}", conn)
#         return _parse_ts(df)
#     finally:
#         conn.close()

# def json_loads_safe(s):
#     """Handle payloads that may be JSON strings or already dict-like."""
#     if s is None or s == "":
#         return {}
#     if isinstance(s, (dict, list)):
#         return s
#     try:
#         return json.loads(s)
#     except Exception:
#         return {"raw": str(s)}

# # ----------------------------
# # Load data
# # ----------------------------
# tables = list_tables()
# with st.expander("📋 Available tables", expanded=False):
#     if tables:
#         st.write(", ".join(tables))
#     else:
#         st.info("No tables found yet. Start the backend to initialise the database schema.")

# url_checks = load_table("url_checks")
# nudge_log = load_table("nudge_log")
# events = load_table("events")

# # ----------------------------
# # Global filters
# # ----------------------------
# # Determine default date range from whichever tables have data
# candidates = []
# for df in (url_checks, nudge_log, events):
#     if not df.empty and "timestamp" in df.columns:
#         candidates += [df["timestamp"].min(), df["timestamp"].max()]

# if candidates:
#     default_start = min(candidates).date()
#     default_end = max(candidates).date()
# else:
#     default_end = datetime.today().date()
#     default_start = (datetime.today() - timedelta(days=30)).date()

# colA, colB, colC, colD = st.columns([2, 2, 2, 2])
# with colA:
#     date_range = st.date_input(
#         "Date Range",
#         value=(default_start, default_end),
#         help="Filters all charts and tables below.",
#     )
# with colB:
#     user_filter = st.text_input("User ID contains", value="", placeholder="e.g. alex01")
# with colC:
#     risk_opts = (
#         sorted(url_checks["risk"].dropna().astype(str).str.lower().unique().tolist())
#         if not url_checks.empty and "risk" in url_checks.columns
#         else []
#     )
#     risk_select = st.multiselect("URL Risk", options=risk_opts, default=risk_opts)
# with colD:
#     ev_types = (
#         sorted(events["event_type"].dropna().astype(str).unique().tolist())
#         if not events.empty and "event_type" in events.columns
#         else []
#     )
#     event_types = st.multiselect("Event Types", options=ev_types, default=ev_types)

# date_start = pd.to_datetime(str(date_range[0]))
# date_end = pd.to_datetime(str(date_range[1])) + pd.Timedelta(days=1) - pd.Timedelta(seconds=1)

# def apply_filters(df: pd.DataFrame, by_user=True) -> pd.DataFrame:
#     if df.empty:
#         return df
#     out = df.copy()
#     if "timestamp" in out.columns:
#         out = out[(out["timestamp"] >= date_start) & (out["timestamp"] <= date_end)]
#     if by_user and user_filter.strip() and "user_id" in out.columns:
#         out = out[out["user_id"].fillna("").str.contains(user_filter.strip(), case=False, na=False)]
#     return out

# uc_f = apply_filters(url_checks)
# if not uc_f.empty and "risk" in uc_f.columns and risk_select:
#     uc_f = uc_f[uc_f["risk"].astype(str).str.lower().isin([r.lower() for r in risk_select])]

# nl_f = apply_filters(nudge_log)
# ev_f = apply_filters(events, by_user=True)
# if not ev_f.empty and "event_type" in ev_f.columns and event_types:
#     ev_f = ev_f[ev_f["event_type"].isin(event_types)]

# # ----------------------------
# # KPIs
# # ----------------------------
# st.subheader("Key Metrics")
# k1, k2, k3, k4, k5 = st.columns(5)

# total_url_checks = int(uc_f.shape[0]) if not uc_f.empty else 0
# high_risk = int(uc_f[uc_f["risk"].astype(str).str.lower() == "high"].shape[0]) if total_url_checks else 0
# med_risk = int(uc_f[uc_f["risk"].astype(str).str.lower() == "medium"].shape[0]) if total_url_checks else 0
# low_risk = int(uc_f[uc_f["risk"].astype(str).str.lower() == "low"].shape[0]) if total_url_checks else 0
# unique_users = uc_f["user_id"].nunique() if ("user_id" in uc_f.columns and not uc_f.empty) else 0

# # Password checks (from events payload)
# pw_ev = ev_f[ev_f["event_type"] == "password_check"].copy() if not ev_f.empty else pd.DataFrame()
# reuse_rate = 0.0
# if not pw_ev.empty and "payload" in pw_ev.columns:
#     payload_df = pw_ev["payload"].apply(json_loads_safe).apply(pd.Series)
#     if "reused" in payload_df.columns:
#         # ✅ robust boolean conversion without downcasting warnings
#         reused_series = (
#             payload_df["reused"]
#             .replace({None: pd.NA})
#             .astype("boolean")        # nullable boolean dtype
#             .fillna(False)            # now safe
#         )
#         reused_count = int(reused_series.astype(int).sum())
#         total_pw = int(reused_series.shape[0])
#         reuse_rate = (reused_count / total_pw * 100.0) if total_pw else 0.0

# k1.metric("Total URL Checks", f"{total_url_checks:,}")
# pct_high = (high_risk / total_url_checks * 100) if total_url_checks else 0
# k2.metric("High-Risk URLs", f"{high_risk:,}", f"{pct_high:.1f}% of checks")
# k3.metric("Medium-Risk URLs", f"{med_risk:,}")
# k4.metric("Unique Users (by checks)", f"{unique_users:,}")
# k5.metric("Password Reuse Rate", f"{reuse_rate:.1f}%")


# # ----------------------------
# # Trends
# # ----------------------------
# st.subheader("Trends")

# # URL checks by day & risk (stacked area)
# if not uc_f.empty and "risk" in uc_f.columns:
#     df_day_risk = (
#         uc_f.assign(day=uc_f["timestamp"].dt.date, Risk=uc_f["risk"].astype(str).str.title())
#             .groupby(["day", "Risk"], as_index=False)
#             .size()
#             .rename(columns={"size": "count"})
#     )
#     st.write("**URL Checks by Day (stacked by Risk)**")
#     st.area_chart(
#         df_day_risk.pivot(index="day", columns="Risk", values="count").fillna(0).sort_index()
#     )
# else:
#     st.info("No URL checks to visualise (table missing or filters exclude all rows).")

# # Events by day (line)
# if not ev_f.empty and "event_type" in ev_f.columns:
#     df_ev = (
#         ev_f.assign(day=ev_f["timestamp"].dt.date)
#             .groupby(["day", "event_type"], as_index=False)
#             .size()
#             .rename(columns={"size": "count", "event_type": "Event"})
#     )
#     st.write("**Events by Day**")
#     st.line_chart(
#         df_ev.pivot(index="day", columns="Event", values="count").fillna(0).sort_index()
#     )
# else:
#     st.info("No events to visualise (table missing or filters exclude all rows).")

# # Phishing decision outcomes over time
# st.subheader("Phishing Decisions Over Time")
# decisions = ev_f[ev_f.get("event_type") == "phishing_decision"].copy() if not ev_f.empty else pd.DataFrame()
# if not decisions.empty:
#     payload_norm = decisions["payload"].apply(json_loads_safe).apply(pd.Series)
#     # merge normalized fields back
#     dec = pd.concat([decisions.reset_index(drop=True), payload_norm], axis=1)
#     dec["day"] = dec["timestamp"].dt.date
#     if "decision" in dec.columns:
#         g = dec.groupby(["day", "decision"], as_index=False).size().rename(columns={"size": "count"})
#         st.area_chart(g.pivot(index="day", columns="decision", values="count").fillna(0).sort_index())
#     else:
#         st.info("No 'decision' field found inside phishing_decision payloads.")
# else:
#     st.info("No phishing decisions logged yet.")

# # Per-user risk trend (share of 'high' by day)
# st.subheader("Per-User Risk Trend (share of HIGH per day)")
# if not uc_f.empty and "risk" in uc_f.columns and "user_id" in uc_f.columns:
#     last30 = uc_f[uc_f["timestamp"] >= (pd.Timestamp.today() - pd.Timedelta(days=30))]
#     if not last30.empty:
#         dfu = (
#             last30.assign(day=last30["timestamp"].dt.date,
#                           is_high=last30["risk"].astype(str).str.lower().eq("high").astype(int))
#                   .groupby(["user_id", "day"], as_index=False)["is_high"].mean()
#                   .rename(columns={"is_high": "high_rate"})
#         )
#         # Wide format: each user's high_rate series
#         pivot = dfu.pivot(index="day", columns="user_id", values="high_rate").fillna(0).sort_index()
#         st.line_chart(pivot)
#     else:
#         st.info("No URL checks in the last 30 days.")
# else:
#     st.info("Insufficient columns to compute per-user risk trend.")

# # Password hygiene trend (reuse vs unique by day)
# st.subheader("Password Hygiene Over Time")
# if not pw_ev.empty:
#     payload_df = pw_ev["payload"].apply(json_loads_safe).apply(pd.Series)
#     if "reused" in payload_df.columns:
#         pw_ev2 = pd.concat([pw_ev.reset_index(drop=True), payload_df[["reused"]]], axis=1)
#         pw_ev2["reused"] = (
#             pw_ev2["reused"]
#             .replace({None: pd.NA})
#             .astype("boolean")
#             .fillna(False)
#             .astype(bool)  # plain bools for charting
#         )
#         pw_ev2["day"] = pw_ev2["timestamp"].dt.date
#         pw_daily = pw_ev2.groupby(["day", "reused"], as_index=False).size().rename(columns={"size": "count"})
#         pw_pivot = pw_daily.pivot(index="day", columns="reused", values="count").fillna(0).sort_index()
#         pw_pivot = pw_pivot.rename(columns={True: "Reused", False: "Unique"})
#         st.area_chart(pw_pivot)
#     else:
#         st.info("Password payloads do not include a 'reused' field.")
# else:
#     st.info("No password check events to visualise.")

# # ----------------------------
# # Nudges & Behaviors
# # ----------------------------
# st.subheader("Nudges & Behaviors")
# if not nudge_log.empty and "behavior" in nudge_log.columns:
#     nl_filtered = apply_filters(nudge_log)
#     if not nl_filtered.empty:
#         top_behaviors = (
#             nl_filtered.groupby("behavior", as_index=False)
#                        .size()
#                        .rename(columns={"size": "count", "behavior": "Behavior"})
#                        .sort_values("count", ascending=False)
#                        .head(10)
#         )
#         c1, c2 = st.columns([2, 3])
#         with c1:
#             st.write("**Top Behaviors Triggering Nudges**")
#             st.dataframe(top_behaviors, use_container_width=True)
#         with c2:
#             st.bar_chart(top_behaviors.set_index("Behavior")["count"])
#     else:
#         st.info("No nudge data in the selected filter window.")
# else:
#     st.info("No nudge data to show (table missing or empty).")

# # ----------------------------
# # Detail tables & exports
# # ----------------------------
# st.subheader("Detail Tables")
# tab1, tab2, tab3, tab4, tab5 = st.tabs(["URL Checks", "Nudges", "Events", "Decisions", "Passwords"])

# with tab1:
#     if not uc_f.empty:
#         cols = [c for c in ["timestamp", "user_id", "url", "risk", "message"] if c in uc_f.columns]
#         st.dataframe(uc_f[cols].sort_values("timestamp", ascending=False), use_container_width=True, height=360)
#         st.download_button(
#             "Download URL Checks (CSV)",
#             data=uc_f.to_csv(index=False).encode("utf-8"),
#             file_name="url_checks_filtered.csv",
#             mime="text/csv",
#             use_container_width=True,
#         )
#     else:
#         st.write("No data to show.")

# with tab2:
#     if not nl_f.empty:
#         cols = [c for c in ["timestamp", "user_id", "behavior", "nudge"] if c in nl_f.columns]
#         st.dataframe(nl_f[cols].sort_values("timestamp", ascending=False), use_container_width=True, height=360)
#         st.download_button(
#             "Download Nudges (CSV)",
#             data=nl_f.to_csv(index=False).encode("utf-8"),
#             file_name="nudge_log_filtered.csv",
#             mime="text/csv",
#             use_container_width=True,
#         )
#     else:
#         st.write("No data to show.")

# with tab3:
#     if not ev_f.empty:
#         cols = [c for c in ["timestamp", "event_type", "user_id", "payload"] if c in ev_f.columns]
#         st.dataframe(ev_f[cols].sort_values("timestamp", ascending=False), use_container_width=True, height=360)
#         st.download_button(
#             "Download Events (CSV)",
#             data=ev_f.to_csv(index=False).encode("utf-8"),
#             file_name="events_filtered.csv",
#             mime="text/csv",
#             use_container_width=True,
#         )
#     else:
#         st.write("No data to show.")

# with tab4:
#     if not decisions.empty:
#         # Show normalized decisions for convenience
#         payload_norm = decisions["payload"].apply(json_loads_safe).apply(pd.Series)
#         dec_tbl = pd.concat([decisions.reset_index(drop=True), payload_norm], axis=1)
#         keep = [c for c in ["timestamp", "user_id", "url", "decision", "nudge_id", "latency_ms", "client"] if c in dec_tbl.columns]
#         st.dataframe(dec_tbl[keep].sort_values("timestamp", ascending=False), use_container_width=True, height=360)
#         st.download_button(
#             "Download Decisions (CSV)",
#             data=dec_tbl.to_csv(index=False).encode("utf-8"),
#             file_name="decisions_filtered.csv",
#             mime="text/csv",
#             use_container_width=True,
#         )
#     else:
#         st.write("No decisions recorded in the selected window.")

# with tab5:
#     pw = load_table("password_checks")
#     if not pw.empty:
#         cols = [c for c in ["timestamp","user_id","verdict","reused","score","length","classes","entropy"] if c in pw.columns]
#         st.dataframe(
#             pw[cols].sort_values("timestamp", ascending=False),
#             use_container_width=True,
#             height=360
#         )
#         st.download_button(
#             "Download Password Checks (CSV)",
#             data=pw.to_csv(index=False).encode("utf-8"),
#             file_name="password_checks.csv",
#             mime="text/csv",
#             use_container_width=True,
#         )
#     else:
#         st.write("No password checks yet.")

# st.caption("© CyberEngineAAgent — Analytics from data/cyber_agent.db")


# app/streamlit_app.py
import os
import json
import sqlite3
from pathlib import Path
from datetime import datetime, timedelta
from typing import List

import pandas as pd
import streamlit as st
import sys
from pathlib import Path
PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
# Try to import per-user summary helper
try:
    from agent.profile_service import user_summary
except Exception:
    user_summary = None  # guarded below

# ----------------------------
# Config & helpers
# ----------------------------
DEFAULT_DB = Path(__file__).resolve().parents[1] / "data" / "cyber_agent.db"
DB_PATH = Path(os.environ.get("CYBER_DB_PATH", str(DEFAULT_DB)))

st.set_page_config(page_title="CyberEngineAAgent — Analytics", layout="wide")
st.title("🔐 CyberEngineAAgent — Analytics Dashboard")
st.caption(f"Database: `{DB_PATH}`")

def _connect() -> sqlite3.Connection:
    if not DB_PATH.exists():
        st.error(
            f"Database not found at `{DB_PATH}`.\n\n"
            f"Start the backend once to initialize tables:\n\n"
            f"  uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload\n\n"
            f"Or set an explicit path via environment variable:\n"
            f"  export CYBER_DB_PATH=/full/path/to/cyber_agent.db"
        )
        st.stop()
    return sqlite3.connect(DB_PATH)

def _table_exists(conn: sqlite3.Connection, name: str) -> bool:
    try:
        cur = conn.cursor()
        cur.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name=? LIMIT 1", (name,))
        return cur.fetchone() is not None
    except Exception:
        return False

@st.cache_data(show_spinner=False)
def list_tables() -> List[str]:
    conn = _connect()
    try:
        rows = pd.read_sql_query(
            "SELECT name FROM sqlite_master WHERE type='table' ORDER BY name", conn
        )
        return rows["name"].tolist()
    finally:
        conn.close()

def _parse_ts(df: pd.DataFrame) -> pd.DataFrame:
    if "timestamp" in df.columns:
        df["timestamp"] = pd.to_datetime(df["timestamp"], errors="coerce")
        df["date"] = df["timestamp"].dt.date
    return df

@st.cache_data(show_spinner=False)
def load_table(name: str) -> pd.DataFrame:
    conn = _connect()
    try:
        if not _table_exists(conn, name):
            return pd.DataFrame()
        df = pd.read_sql_query(f"SELECT * FROM {name}", conn)
        return _parse_ts(df)
    finally:
        conn.close()

def json_loads_safe(s):
    """Handle payloads that may be JSON strings or already dict-like."""
    if s is None or s == "":
        return {}
    if isinstance(s, (dict, list)):
        return s
    try:
        return json.loads(s)
    except Exception:
        return {"raw": str(s)}

# ----------------------------
# Load data
# ----------------------------
tables = list_tables()
with st.expander("📋 Available tables", expanded=False):
    if tables:
        st.write(", ".join(tables))
    else:
        st.info("No tables found yet. Start the backend to initialise the database schema.")

url_checks = load_table("url_checks")
nudge_log = load_table("nudge_log")
events = load_table("events")

# ----------------------------
# Global filters
# ----------------------------
candidates = []
for df in (url_checks, nudge_log, events):
    if not df.empty and "timestamp" in df.columns:
        candidates += [df["timestamp"].min(), df["timestamp"].max()]

if candidates:
    default_start = min(candidates).date()
    default_end = max(candidates).date()
else:
    default_end = datetime.today().date()
    default_start = (datetime.today() - timedelta(days=30)).date()

colA, colB, colC, colD = st.columns([2, 2, 2, 2])
with colA:
    date_range = st.date_input(
        "Date Range",
        value=(default_start, default_end),
        help="Filters all charts and tables below.",
    )
with colB:
    user_filter = st.text_input("User ID contains", value="", placeholder="e.g. alex01")
with colC:
    risk_opts = (
        sorted(url_checks["risk"].dropna().astype(str).str.lower().unique().tolist())
        if not url_checks.empty and "risk" in url_checks.columns
        else []
    )
    risk_select = st.multiselect("URL Risk", options=risk_opts, default=risk_opts)
with colD:
    ev_types = (
        sorted(events["event_type"].dropna().astype(str).unique().tolist())
        if not events.empty and "event_type" in events.columns
        else []
    )
    event_types = st.multiselect("Event Types", options=ev_types, default=ev_types)

date_start = pd.to_datetime(str(date_range[0]))
date_end = pd.to_datetime(str(date_range[1])) + pd.Timedelta(days=1) - pd.Timedelta(seconds=1)

def apply_filters(df: pd.DataFrame, by_user=True) -> pd.DataFrame:
    if df.empty:
        return df
    out = df.copy()
    if "timestamp" in out.columns:
        out = out[(out["timestamp"] >= date_start) & (out["timestamp"] <= date_end)]
    if by_user and user_filter.strip() and "user_id" in out.columns:
        out = out[out["user_id"].fillna("").str.contains(user_filter.strip(), case=False, na=False)]
    return out

uc_f = apply_filters(url_checks)
if not uc_f.empty and "risk" in uc_f.columns and risk_select:
    uc_f = uc_f[uc_f["risk"].astype(str).str.lower().isin([r.lower() for r in risk_select])]

nl_f = apply_filters(nudge_log)
ev_f = apply_filters(events, by_user=True)
if not ev_f.empty and "event_type" in ev_f.columns and event_types:
    ev_f = ev_f[ev_f["event_type"].isin(event_types)]

# ----------------------------
# KPIs
# ----------------------------
st.subheader("Key Metrics")
k1, k2, k3, k4, k5 = st.columns(5)

total_url_checks = int(uc_f.shape[0]) if not uc_f.empty else 0
high_risk = int(uc_f[uc_f["risk"].astype(str).str.lower() == "high"].shape[0]) if total_url_checks else 0
med_risk = int(uc_f[uc_f["risk"].astype(str).str.lower() == "medium"].shape[0]) if total_url_checks else 0
low_risk = int(uc_f[uc_f["risk"].astype(str).str.lower() == "low"].shape[0]) if total_url_checks else 0
unique_users = uc_f["user_id"].nunique() if ("user_id" in uc_f.columns and not uc_f.empty) else 0

# Password checks (from events payload)
pw_ev = ev_f[ev_f["event_type"] == "password_check"].copy() if not ev_f.empty else pd.DataFrame()
reuse_rate = 0.0
if not pw_ev.empty and "payload" in pw_ev.columns:
    payload_df = pw_ev["payload"].apply(json_loads_safe).apply(pd.Series)
    if "reused" in payload_df.columns:
        reused_series = (
            payload_df["reused"]
            .replace({None: pd.NA})
            .astype("boolean")
            .fillna(False)
        )
        reused_count = int(reused_series.astype(int).sum())
        total_pw = int(reused_series.shape[0])
        reuse_rate = (reused_count / total_pw * 100.0) if total_pw else 0.0

k1.metric("Total URL Checks", f"{total_url_checks:,}")
pct_high = (high_risk / total_url_checks * 100) if total_url_checks else 0
k2.metric("High-Risk URLs", f"{high_risk:,}", f"{pct_high:.1f}% of checks")
k3.metric("Medium-Risk URLs", f"{med_risk:,}")
k4.metric("Unique Users (by checks)", f"{unique_users:,}")
k5.metric("Password Reuse Rate", f"{reuse_rate:.1f}%")

# ----------------------------
# Per-User Security Summary
# ----------------------------
st.subheader("Per-User Security Summary")
if user_summary is None:
    st.info("Per-user summary is unavailable (couldn't import agent.profile_service).")
else:
    col_uid, col_days = st.columns([2, 1])
    with col_uid:
        summary_uid = st.text_input("User ID for summary", value="user_001", key="summary_uid")
    with col_days:
        summary_days = st.number_input("Window (days)", min_value=7, max_value=180, value=30, step=1, key="summary_days")

    if st.button("Generate Summary", use_container_width=True):
        try:
            s = user_summary(summary_uid, int(summary_days))
        except Exception as e:
            st.error(f"Failed to load summary: {e}")
            s = None

        if s:
            m1, m2, m3 = st.columns(3)
            m1.metric("High-Risk URL Rate", f"{s.get('high_risk_rate', 0)*100:.1f}%")
            reuse_r = s.get("password", {}).get("reuse_rate", 0.0)
            m2.metric("Password Reuse Rate", f"{reuse_r*100:.1f}%")
            total_checks_user = sum(s.get("risk_counts", {}).values()) if s.get("risk_counts") else 0
            m3.metric("Total URL Checks", f"{total_checks_user:,}")

            # Charts / tables
            rc = pd.Series(s.get("risk_counts", {})).sort_index()
            st.write("**URL Risk Distribution (counts in window)**")
            if not rc.empty:
                st.bar_chart(rc)
            else:
                st.info("No URL checks for this user in the selected window.")

            nudges = pd.Series(s.get("nudges", {})).sort_values(ascending=False)
            st.write("**Nudges Sent (by behavior)**")
            if not nudges.empty:
                st.bar_chart(nudges)
            else:
                st.info("No nudges for this user in the selected window.")

            pw_counts = pd.Series(s.get("password", {}).get("counts", {}))
            st.write("**Password Outcomes (counts)**")
            if not pw_counts.empty:
                st.table(pw_counts.rename_axis("outcome").to_frame("count"))
            else:
                st.info("No password checks for this user in the selected window.")

            with st.expander("Raw summary (JSON)"):
                st.json(s)

            st.caption(f"Window: last {s.get('window_days', summary_days)} days • User: {s.get('user_id', summary_uid)}")

# ----------------------------
# Trends
# ----------------------------
st.subheader("Trends")

# URL checks by day & risk (stacked area)
if not uc_f.empty and "risk" in uc_f.columns:
    df_day_risk = (
        uc_f.assign(day=uc_f["timestamp"].dt.date, Risk=uc_f["risk"].astype(str).str.title())
          .groupby(["day", "Risk"], as_index=False)
          .size()
          .rename(columns={"size": "count"})
    )
    st.write("**URL Checks by Day (stacked by Risk)**")
    st.area_chart(
        df_day_risk.pivot(index="day", columns="Risk", values="count").fillna(0).sort_index()
    )
else:
    st.info("No URL checks to visualise (table missing or filters exclude all rows).")

# Events by day (line)
if not ev_f.empty and "event_type" in ev_f.columns:
    df_ev = (
        ev_f.assign(day=ev_f["timestamp"].dt.date)
            .groupby(["day", "event_type"], as_index=False)
            .size()
            .rename(columns={"size": "count", "event_type": "Event"})
    )
    st.write("**Events by Day**")
    st.line_chart(
        df_ev.pivot(index="day", columns="Event", values="count").fillna(0).sort_index()
    )
else:
    st.info("No events to visualise (table missing or filters exclude all rows).")

# Phishing decision outcomes over time
st.subheader("Phishing Decisions Over Time")
decisions = ev_f[ev_f.get("event_type") == "phishing_decision"].copy() if not ev_f.empty else pd.DataFrame()
if not decisions.empty:
    payload_norm = decisions["payload"].apply(json_loads_safe).apply(pd.Series)
    dec = pd.concat([decisions.reset_index(drop=True), payload_norm], axis=1)
    dec["day"] = dec["timestamp"].dt.date
    if "decision" in dec.columns:
        g = dec.groupby(["day", "decision"], as_index=False).size().rename(columns={"size": "count"})
        st.area_chart(g.pivot(index="day", columns="decision", values="count").fillna(0).sort_index())
    else:
        st.info("No 'decision' field found inside phishing_decision payloads.")
else:
    st.info("No phishing decisions logged yet.")

# Per-user risk trend (share of 'high' by day)
st.subheader("Per-User Risk Trend (share of HIGH per day)")
if not uc_f.empty and "risk" in uc_f.columns and "user_id" in uc_f.columns:
    last30 = uc_f[uc_f["timestamp"] >= (pd.Timestamp.today() - pd.Timedelta(days=30))]
    if not last30.empty:
        dfu = (
            last30.assign(day=last30["timestamp"].dt.date,
                          is_high=last30["risk"].astype(str).str.lower().eq("high").astype(int))
                  .groupby(["user_id", "day"], as_index=False)["is_high"].mean()
                  .rename(columns={"is_high": "high_rate"})
        )
        pivot = dfu.pivot(index="day", columns="user_id", values="high_rate").fillna(0).sort_index()
        st.line_chart(pivot)
    else:
        st.info("No URL checks in the last 30 days.")
else:
    st.info("Insufficient columns to compute per-user risk trend.")

# Password hygiene trend (reuse vs unique by day)
st.subheader("Password Hygiene Over Time")
if not pw_ev.empty:
    payload_df = pw_ev["payload"].apply(json_loads_safe).apply(pd.Series)
    if "reused" in payload_df.columns:
        pw_ev2 = pd.concat([pw_ev.reset_index(drop=True), payload_df[["reused"]]], axis=1)
        pw_ev2["reused"] = (
            pw_ev2["reused"]
            .replace({None: pd.NA})
            .astype("boolean")
            .fillna(False)
            .astype(bool)
        )
        pw_ev2["day"] = pw_ev2["timestamp"].dt.date
        pw_daily = pw_ev2.groupby(["day", "reused"], as_index=False).size().rename(columns={"size": "count"})
        pw_pivot = pw_daily.pivot(index="day", columns="reused", values="count").fillna(0).sort_index()
        pw_pivot = pw_pivot.rename(columns={True: "Reused", False: "Unique"})
        st.area_chart(pw_pivot)
    else:
        st.info("Password payloads do not include a 'reused' field.")
else:
    st.info("No password check events to visualise.")

# ----------------------------
# Nudges & Behaviors
# ----------------------------
st.subheader("Nudges & Behaviors")
if not nudge_log.empty and "behavior" in nudge_log.columns:
    nl_filtered = apply_filters(nudge_log)
    if not nl_filtered.empty:
        top_behaviors = (
            nl_filtered.groupby("behavior", as_index=False)
                       .size()
                       .rename(columns={"size": "count", "behavior": "Behavior"})
                       .sort_values("count", ascending=False)
                       .head(10)
        )
        c1, c2 = st.columns([2, 3])
        with c1:
            st.write("**Top Behaviors Triggering Nudges**")
            st.dataframe(top_behaviors, use_container_width=True)
        with c2:
            st.bar_chart(top_behaviors.set_index("Behavior")["count"])
    else:
        st.info("No nudge data in the selected filter window.")
else:
    st.info("No nudge data to show (table missing or empty).")

# ----------------------------
# Detail tables & exports
# ----------------------------
st.subheader("Detail Tables")
tab1, tab2, tab3, tab4, tab5 = st.tabs(["URL Checks", "Nudges", "Events", "Decisions", "Passwords"])

with tab1:
    if not uc_f.empty:
        cols = [c for c in ["timestamp", "user_id", "url", "risk", "message"] if c in uc_f.columns]
        st.dataframe(uc_f[cols].sort_values("timestamp", ascending=False), use_container_width=True, height=360)
        st.download_button(
            "Download URL Checks (CSV)",
            data=uc_f.to_csv(index=False).encode("utf-8"),
            file_name="url_checks_filtered.csv",
            mime="text/csv",
            use_container_width=True,
        )
    else:
        st.write("No data to show.")

with tab2:
    if not nl_f.empty:
        cols = [c for c in ["timestamp", "user_id", "behavior", "nudge"] if c in nl_f.columns]
        st.dataframe(nl_f[cols].sort_values("timestamp", ascending=False), use_container_width=True, height=360)
        st.download_button(
            "Download Nudges (CSV)",
            data=nl_f.to_csv(index=False).encode("utf-8"),
            file_name="nudge_log_filtered.csv",
            mime="text/csv",
            use_container_width=True,
        )
    else:
        st.write("No data to show.")

with tab3:
    if not ev_f.empty:
        cols = [c for c in ["timestamp", "event_type", "user_id", "payload"] if c in ev_f.columns]
        st.dataframe(ev_f[cols].sort_values("timestamp", ascending=False), use_container_width=True, height=360)
        st.download_button(
            "Download Events (CSV)",
            data=ev_f.to_csv(index=False).encode("utf-8"),
            file_name="events_filtered.csv",
            mime="text/csv",
            use_container_width=True,
        )
    else:
        st.write("No data to show.")

with tab4:
    if not decisions.empty:
        payload_norm = decisions["payload"].apply(json_loads_safe).apply(pd.Series)
        dec_tbl = pd.concat([decisions.reset_index(drop=True), payload_norm], axis=1)
        keep = [c for c in ["timestamp", "user_id", "url", "decision", "nudge_id", "latency_ms", "client"] if c in dec_tbl.columns]
        st.dataframe(dec_tbl[keep].sort_values("timestamp", ascending=False), use_container_width=True, height=360)
        st.download_button(
            "Download Decisions (CSV)",
            data=dec_tbl.to_csv(index=False).encode("utf-8"),
            file_name="decisions_filtered.csv",
            mime="text/csv",
            use_container_width=True,
        )
    else:
        st.write("No decisions recorded in the selected window.")

with tab5:
    pw = load_table("password_checks")
    if not pw.empty:
        cols = [c for c in ["timestamp","user_id","verdict","reused","score","length","classes","entropy"] if c in pw.columns]
        st.dataframe(
            pw[cols].sort_values("timestamp", ascending=False),
            use_container_width=True,
            height=360
        )
        st.download_button(
            "Download Password Checks (CSV)",
            data=pw.to_csv(index=False).encode("utf-8"),
            file_name="password_checks.csv",
            mime="text/csv",
            use_container_width=True,
        )
    else:
        st.write("No password checks yet.")

st.caption("© CyberEngineAAgent — Analytics from data/cyber_agent.db")
