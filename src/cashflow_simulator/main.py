from datetime import date, timedelta
import pandas as pd

START_DATE = date(2025,1,1)
OPENING_CASH = 6_00_00_000



vendor_ap = pd.DataFrame([
    {"vendor": "Contractor A", "amount": 1_20_00_000, "due_date": date(2025, 1, 20)},
    {"vendor": "Contractor B", "amount": 1_80_00_000, "due_date": date(2025, 2, 10)},
    {"vendor": "Contractor C", "amount": 90_00_000,  "due_date": date(2025, 2, 15)},
])

customer_ar = pd.DataFrame([
    {"customer": "Buyer X", "amount": 1_50_00_000, "receipt_date": date(2025, 1, 25)},
    {"customer": "Buyer Y", "amount": 2_00_00_000, "receipt_date": date(2025, 2, 5)},
])

def build_event_calendar(vendor_ap, customer_ar):
    events = []

    for _, row in vendor_ap.iterrows():
        events.append({
            "date": row["due_date"],
            "type": "cash_out",
            "amount": row["amount"],
            "source": row["vendor"]
        })

    for _, row in customer_ar.iterrows():
        events.append({
            "date": row["receipt_date"],
            "type": "cash_in",
            "amount": row["amount"],
            "source": row["customer"]
        })

    return pd.DataFrame(events)

events_df = build_event_calendar(vendor_ap, customer_ar)

def simulate_cash_90_days(
    start_date,
    opening_cash,
    events_df,
    days=90
):
    cash = opening_cash
    timeline = []

    for day_offset in range(days):
        current_date = start_date + timedelta(days=day_offset)

        todays_events = events_df[events_df["date"] == current_date]

        cash_in = todays_events[todays_events["type"] == "cash_in"]["amount"].sum()
        cash_out = todays_events[todays_events["type"] == "cash_out"]["amount"].sum()

        cash = cash + cash_in - cash_out

        timeline.append({
            "date": current_date,
            "cash_in": cash_in,
            "cash_out": cash_out,
            "closing_cash": cash
        })

    return pd.DataFrame(timeline)

cash_timeline = simulate_cash_90_days(
    START_DATE,
    OPENING_CASH,
    events_df
)

DANGER_LEVEL = 5_00_00_000   # ₹5 Cr

risk_days = cash_timeline[cash_timeline["closing_cash"] < DANGER_LEVEL]

if not risk_days.empty:
    first_risk = risk_days.iloc[0]
    print("⚠️ CASH RISK DETECTED")
    print("Date:", first_risk["date"])
    print("Cash Balance:", first_risk["closing_cash"])
else:
    print("✅ Cash is safe for next 90 days")

