import streamlit as st
import pandas as pd
import numpy as np

st.set_page_config(
    page_title="CIT Financial Model – Soft-Skin",
    layout="wide"
)

st.title("💰 Cash-in-Transit Financial Model – Soft-Skin Scenario")

st.markdown(
    "This app is a web version of your **CIT DASHBOARD SOFT SKIN.xlsx** model. "
    "All key assumptions from the *Inputs* sheet can be adjusted and the app "
    "rebuilds the *Monthly Cash Flow*, *Annual Cash Flow*, and *Dashboard KPIs*."
)

# ---------- GLOBAL INPUTS (SIDEBAR) ----------

with st.sidebar:
    st.header("Global assumptions")
    start_year = st.number_input("Start year", value=2026, step=1)
    projection_years = st.number_input("Projection years", min_value=1, max_value=10, value=5, step=1)
    months_per_year = 12

    st.header("Fleet build-up")
    initial_vehicles = st.number_input("Initial vehicles", value=3, min_value=1, step=1)
    max_vehicles = st.number_input("Max vehicles", value=10, min_value=initial_vehicles, step=1)
    vehicle_add_interval = st.number_input("Vehicle add interval (months)", value=6, min_value=1, step=1)

tabs = st.tabs(["Inputs", "Cash Flows", "Dashboard"])

# ---------- DETAILED INPUTS TAB ----------

with tabs[0]:
    st.subheader("Revenue & pricing assumptions")

    col1, col2, col3 = st.columns(3)
    with col1:
        std_rev_per_stop = st.number_input("Standard revenue per stop (USD)", value=50.0, step=1.0)
        working_days = st.number_input("Working days per month", value=22, step=1)
        stops_per_vehicle_base = st.number_input("Stops per vehicle per day (base)", value=6, step=1)
    with col2:
        share_standard = st.number_input("Share of standard per-stop revenue", value=0.4, min_value=0.0, max_value=1.0, step=0.05)
        share_contracts = st.number_input("Share of monthly contracts revenue", value=0.4, min_value=0.0, max_value=1.0, step=0.05)
        share_privileged = st.number_input("Share of privileged / one-off", value=0.2, min_value=0.0, max_value=1.0, step=0.05)
    with col3:
        share_atm_1_3 = st.number_input("Share of ATM revenue (Years 1–3)", value=0.0, min_value=0.0, max_value=1.0, step=0.05)
        share_atm_4_5 = st.number_input("Share of ATM revenue (Years 4–5)", value=0.15, min_value=0.0, max_value=1.0, step=0.05)
        rev_growth_per_year = st.number_input("Revenue growth per year", value=0.0, step=0.01, format="%.2f")

    st.markdown("#### Per-vehicle monthly revenue by year (used directly in cash-flow)")
    c1, c2, c3, c4, c5 = st.columns(5)
    with c1:
        rev_y1 = st.number_input("Year 1", value=4285.71, step=100.0)
    with c2:
        rev_y2 = st.number_input("Year 2", value=5454.55, step=100.0)
    with c3:
        rev_y3 = st.number_input("Year 3", value=6333.33, step=100.0)
    with c4:
        rev_y4 = st.number_input("Year 4", value=7807.02, step=100.0)
    with c5:
        rev_y5 = st.number_input("Year 5", value=9000.0, step=100.0)

    st.divider()
    st.subheader("Salaries & HR")

    c1, c2, c3 = st.columns(3)
    with c1:
        crew_salary_per_guard = st.number_input("Crew salary per guard (monthly)", value=800.0, step=50.0)
        crew_members_per_vehicle = st.number_input("Crew members per vehicle", value=3, min_value=1, step=1)
    with c2:
        dispatcher_salary = st.number_input("Dispatcher salary (monthly)", value=1100.0, step=50.0)
        supervisor_salary = st.number_input("Security & training supervisor salary", value=1800.0, step=50.0)
    with c3:
        manager_salary = st.number_input("CIT manager salary", value=2600.0, step=50.0)
        assistant_salary = st.number_input("Assistant / additional manager salary", value=2000.0, step=50.0)

    c4, c5 = st.columns(2)
    with c4:
        bonus_pct_y12 = st.number_input("Bonus / incentive % (Years 1–2)", value=0.05, min_value=0.0, max_value=1.0, step=0.01, format="%.2f")
    with c5:
        bonus_extra_from_y3 = st.number_input("Additional bonus % from Year 3", value=0.05, min_value=0.0, max_value=1.0, step=0.01, format="%.2f")

    st.divider()
    st.subheader("Per-vehicle OPEX & insurance")

    c1, c2, c3 = st.columns(3)
    with c1:
        fuel_per_vehicle = st.number_input("Fuel per vehicle per month", value=250.0, step=10.0)
        maint_per_vehicle = st.number_input("Maintenance per vehicle per month", value=75.0, step=10.0)
    with c2:
        comm_tracking_per_vehicle = st.number_input("Comms & tracking per vehicle per month", value=90.0, step=5.0)
        motor_ins_per_vehicle_year = st.number_input("Motor insurance per vehicle per year", value=900.0, step=50.0)
    with c3:
        workplace_ins_per_guard_year = st.number_input("Workplace accident per crew member per year", value=200.0, step=10.0)

    st.markdown("##### CIT insurance scaling (3 → max vehicles)")
    c4, c5, c6 = st.columns(3)
    with c4:
        cit_ins_total_3 = st.number_input("CIT insurance total @ 3 vehicles / year", value=20000.0, step=1000.0)
    with c5:
        cit_ins_total_10 = st.number_input("CIT insurance total @ 10 vehicles / year", value=40000.0, step=1000.0)
    with c6:
        cost_inflation_per_year = st.number_input("Cost inflation per year (for OPEX)", value=0.0, step=0.01, format="%.2f")

    st.divider()
    st.subheader("Fixed monthly OPEX")

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        office_rent = st.number_input("Office rent (monthly)", value=1500.0, step=50.0)
    with c2:
        utilities = st.number_input("Utilities & cleaning (monthly)", value=350.0, step=20.0)
    with c3:
        office_supplies = st.number_input("Office supplies & misc (monthly)", value=50.0, step=10.0)
    with c4:
        fixed_comms = st.number_input("Fixed comms (office, monthly)", value=50.0, step=10.0)

    st.divider()
    st.subheader("CAPEX / Initial investment")

    c1, c2, c3 = st.columns(3)
    with c1:
        soft_vehicle_cost = st.number_input("Soft-skin vehicle cost", value=40000.0, step=1000.0)
        service_vehicle_cost = st.number_input("Service vehicle cost", value=10000.0, step=500.0)
    with c2:
        tech_fit_out = st.number_input("Tech & fit-out (3 vehicles)", value=7500.0, step=500.0)
        weapons_gear = st.number_input("Weapons & gear (3 teams)", value=21000.0, step=500.0)
    with c3:
        office_infra = st.number_input("Office infrastructure", value=22500.0, step=500.0)
        security_upgrades = st.number_input("Security upgrades", value=2500.0, step=100.0)

    c4, c5, c6 = st.columns(3)
    with c4:
        licensing_permits = st.number_input("Licensing & permits", value=500.0, step=100.0)
    with c5:
        recruit_training = st.number_input("Recruitment & training", value=2500.0, step=100.0)
    with c6:
        working_cap_reserve = st.number_input("Working capital reserve", value=50000.0, step=1000.0)

    c7, c8 = st.columns(2)
    with c7:
        prelaunch_wc = st.number_input("Pre-launch working capital (3–4 months)", value=30000.0, step=1000.0)
    with c8:
        initial_vehicles_for_capex = st.number_input("Initial vehicles count (for CAPEX)", value=3, min_value=1, step=1)

    st.markdown("##### Additional vehicle CAPEX by year (matches Annual CF CAPEX column)")
    d1, d2, d3, d4, d5 = st.columns(5)
    with d1:
        capex_y1 = st.number_input("Year 1 CAPEX (vehicles)", value=40000.0, step=5000.0)
    with d2:
        capex_y2 = st.number_input("Year 2 CAPEX (vehicles)", value=80000.0, step=5000.0)
    with d3:
        capex_y3 = st.number_input("Year 3 CAPEX (vehicles)", value=80000.0, step=5000.0)
    with d4:
        capex_y4 = st.number_input("Year 4 CAPEX (vehicles)", value=80000.0, step=5000.0)
    with d5:
        capex_y5 = st.number_input("Year 5 CAPEX (vehicles)", value=0.0, step=5000.0)

# ---------- PACK PARAMETERS ----------

params = dict(
    start_year=int(start_year),
    projection_years=int(projection_years),
    months_per_year=int(months_per_year),
    initial_vehicles=int(initial_vehicles),
    max_vehicles=int(max_vehicles),
    vehicle_add_interval=int(vehicle_add_interval),
    std_rev_per_stop=float(std_rev_per_stop),
    working_days=int(working_days),
    stops_per_vehicle_base=int(stops_per_vehicle_base),
    rev_growth_per_year=float(rev_growth_per_year),
    cost_inflation_per_year=float(cost_inflation_per_year),
    share_standard=float(share_standard),
    share_monthly_contracts=float(share_contracts),
    share_privileged=float(share_privileged),
    share_atm_1_3=float(share_atm_1_3),
    share_atm_4_5=float(share_atm_4_5),
    crew_salary_per_guard=float(crew_salary_per_guard),
    crew_members_per_vehicle=int(crew_members_per_vehicle),
    dispatcher_salary=float(dispatcher_salary),
    supervisor_salary=float(supervisor_salary),
    manager_salary=float(manager_salary),
    assistant_salary=float(assistant_salary),
    bonus_pct_y12=float(bonus_pct_y12),
    bonus_extra_from_y3=float(bonus_extra_from_y3),
    fuel_per_vehicle=float(fuel_per_vehicle),
    maint_per_vehicle=float(maint_per_vehicle),
    comm_tracking_per_vehicle=float(comm_tracking_per_vehicle),
    motor_ins_per_vehicle_year=float(motor_ins_per_vehicle_year),
    workplace_ins_per_guard_year=float(workplace_ins_per_guard_year),
    cit_ins_total_3=float(cit_ins_total_3),
    cit_ins_total_10=float(cit_ins_total_10),
    office_rent=float(office_rent),
    utilities=float(utilities),
    office_supplies=float(office_supplies),
    fixed_comms=float(fixed_comms),
    soft_vehicle_cost=float(soft_vehicle_cost),
    service_vehicle_cost=float(service_vehicle_cost),
    tech_fit_out=float(tech_fit_out),
    weapons_gear=float(weapons_gear),
    office_infra=float(office_infra),
    security_upgrades=float(security_upgrades),
    licensing_permits=float(licensing_permits),
    recruit_training=float(recruit_training),
    working_cap_reserve=float(working_cap_reserve),
    prelaunch_wc=float(prelaunch_wc),
    initial_vehicles_for_capex=int(initial_vehicles_for_capex),
)

per_vehicle_rev_by_year = {
    1: float(rev_y1),
    2: float(rev_y2),
    3: float(rev_y3),
    4: float(rev_y4),
    5: float(rev_y5),
}

capex_schedule = {
    1: float(capex_y1),
    2: float(capex_y2),
    3: float(capex_y3),
    4: float(capex_y4),
    5: float(capex_y5),
}

# Derived: initial investment total (replicates Initial_Investment!C13)
initial_invest_total = (
    params["initial_vehicles_for_capex"] * params["soft_vehicle_cost"]
    + params["service_vehicle_cost"]
    + params["tech_fit_out"]
    + params["weapons_gear"]
    + params["office_infra"]
    + params["security_upgrades"]
    + params["licensing_permits"]
    + params["recruit_training"]
    + params["working_cap_reserve"]
    + params["prelaunch_wc"]
)

# ---------- CORE CALCULATION FUNCTIONS ----------

def compute_monthly_model(params, per_rev, initial_capex):
    mpy = params["months_per_year"]
    total_months = params["projection_years"] * mpy
    rows = []

    for idx in range(1, total_months + 1):
        month_index = idx
        year_number = (idx - 1) // mpy + 1
        month_in_year = (idx - 1) % mpy + 1
        calendar_year = params["start_year"] + year_number - 1

        # Fleet size (same logic as Cash_Flow_Monthly!E2)
        fleet_size = min(
            params["initial_vehicles"] + (idx - 1) // params["vehicle_add_interval"],
            params["max_vehicles"],
        )

        # CIT insurance per vehicle per month (same as Cash_Flow_Monthly!J2)
        if fleet_size <= 0:
            cit_per_vehicle = 0.0
        else:
            cit_total_year = params["cit_ins_total_3"] + (
                params["cit_ins_total_10"] - params["cit_ins_total_3"]
            ) * ((fleet_size - 3) / (params["max_vehicles"] - 3))
            cit_per_vehicle = cit_total_year / fleet_size / 12.0

        # Revenue per vehicle per month (Pricing!D41:D45)
        rev_per_vehicle = per_rev.get(year_number, per_rev[max(per_rev.keys())])
        total_revenue = rev_per_vehicle * fleet_size

        # Bonus factors
        bonus_factor_y12 = 1 + params["bonus_pct_y12"]
        bonus_factor_y3plus = 1 + params["bonus_pct_y12"] + params["bonus_extra_from_y3"]
        bonus_factor = bonus_factor_y12 if year_number <= 2 else bonus_factor_y3plus

        # Crew payroll per vehicle
        base_crew_pay_per_vehicle = (
            params["crew_salary_per_guard"] * params["crew_members_per_vehicle"]
        )

        # Direct per-vehicle OPEX (fuel, maint, comms, insurance)
        fuel = params["fuel_per_vehicle"]
        maint = params["maint_per_vehicle"]
        comms = params["comm_tracking_per_vehicle"]
        motor_ins = params["motor_ins_per_vehicle_year"] / 12.0
        workplace_ins = (
            params["workplace_ins_per_guard_year"] / 12.0 * params["crew_members_per_vehicle"]
        )
        direct_var_opex = fuel + maint + comms + motor_ins + workplace_ins

        variable_opex_per_vehicle = (
            base_crew_pay_per_vehicle * bonus_factor
            + direct_var_opex
            + cit_per_vehicle
        )

        # Fixed OPEX: base office + management & dispatch
        base_fixed_opex = (
            params["office_rent"]
            + params["utilities"]
            + params["office_supplies"]
            + params["fixed_comms"]
        )
        base_mgmt_dispatch = (
            params["dispatcher_salary"]
            + params["supervisor_salary"]
            + params["manager_salary"]
        )
        extra_dispatcher = params["dispatcher_salary"] if year_number >= 4 else 0.0
        extra_assistant = params["assistant_salary"] if year_number >= 5 else 0.0

        fixed_opex = (
            base_fixed_opex
            + base_mgmt_dispatch * bonus_factor
            + extra_dispatcher
            + extra_assistant
        )

        total_opex = fleet_size * variable_opex_per_vehicle + fixed_opex
        net_cash_flow = total_revenue - total_opex

        rows.append(
            dict(
                Month_Index=month_index,
                Year_Number=year_number,
                Month_in_Year=month_in_year,
                Calendar_Year=calendar_year,
                Fleet_Size=fleet_size,
                Revenue_per_Vehicle=rev_per_vehicle,
                Total_Revenue=total_revenue,
                Variable_OPEX_per_Vehicle=variable_opex_per_vehicle,
                Fixed_OPEX=fixed_opex,
                CIT_Insurance_per_Vehicle=cit_per_vehicle,
                Total_OPEX=total_opex,
                Net_Cash_Flow=net_cash_flow,
            )
        )

    df = pd.DataFrame(rows)

    # Cumulative net starting from -initial CAPEX (Dashboard logic)
    cumulative = []
    running = -initial_capex
    for v in df["Net_Cash_Flow"]:
        running += v
        cumulative.append(running)
    df["Cumulative_Net"] = cumulative

    return df

def compute_annual_model(df_monthly, initial_capex, capex_by_year):
    # Aggregate by year (similar to Cash_Flow_Annual)
    g = df_monthly.groupby("Year_Number", as_index=False)
    annual = g.agg(
        Calendar_Year=("Calendar_Year", "first"),
        Avg_Fleet_Size=("Fleet_Size", "mean"),
        Total_Revenue=("Total_Revenue", "sum"),
        Total_Fixed_OPEX=("Fixed_OPEX", "sum"),
        Total_OPEX=("Total_OPEX", "sum"),
        Net_Before_CAPEX=("Net_Cash_Flow", "sum"),
    )

    # CAPEX schedule (Year 1..5)
    annual["CAPEX_Vehicles"] = annual["Year_Number"].map(capex_by_year).fillna(0.0)
    annual["Net_After_CAPEX"] = annual["Net_Before_CAPEX"] - annual["CAPEX_Vehicles"]

    # Cumulative net after CAPEX, starting from -initial_capex
    cum = []
    running = -initial_capex
    for _, row in annual.iterrows():
        running += row["Net_After_CAPEX"]
        cum.append(running)
    annual["Cumulative_Net"] = cum

    return annual

# ---------- RUN MODEL ----------

df_monthly = compute_monthly_model(params, per_vehicle_rev_by_year, initial_invest_total)
df_annual = compute_annual_model(df_monthly, initial_invest_total, capex_schedule)

# ---------- CASH FLOWS TAB ----------

with tabs[1]:
    st.subheader("Monthly cash flow (60 months)")

    st.dataframe(
        df_monthly[
            [
                "Month_Index",
                "Year_Number",
                "Month_in_Year",
                "Calendar_Year",
                "Fleet_Size",
                "Total_Revenue",
                "Total_OPEX",
                "Net_Cash_Flow",
                "Cumulative_Net",
            ]
        ],
        use_container_width=True,
        height=400,
    )

    st.markdown("#### Charts")

    c1, c2 = st.columns(2)

    with c1:
        st.markdown("**Fleet size over time**")
        st.line_chart(df_monthly.set_index("Month_Index")["Fleet_Size"])

        st.markdown("**Cumulative net cash flow**")
        st.line_chart(df_monthly.set_index("Month_Index")["Cumulative_Net"])

    with c2:
        st.markdown("**Revenue vs. total OPEX**")
        st.line_chart(
            df_monthly.set_index("Month_Index")[["Total_Revenue", "Total_OPEX"]]
        )

    st.markdown("#### Annual cash flow summary")
    st.dataframe(
        df_annual[
            [
                "Year_Number",
                "Calendar_Year",
                "Avg_Fleet_Size",
                "Total_Revenue",
                "Total_OPEX",
                "Net_Before_CAPEX",
                "CAPEX_Vehicles",
                "Net_After_CAPEX",
                "Cumulative_Net",
            ]
        ],
        use_container_width=True,
    )

# ---------- DASHBOARD TAB ----------

with tabs[2]:
    st.subheader("Key KPIs")

    # Break-even month: first month where cumulative >= 0
    breakeven_row = df_monthly[df_monthly["Cumulative_Net"] >= 0].head(1)
    if not breakeven_row.empty:
        be_month_index = int(breakeven_row["Month_Index"].iloc[0])
        be_year_number = int(breakeven_row["Year_Number"].iloc[0])
        be_calendar_year = int(breakeven_row["Calendar_Year"].iloc[0])
    else:
        be_month_index = None
        be_year_number = None
        be_calendar_year = None

    kpi1, kpi2, kpi3, kpi4 = st.columns(4)
    with kpi1:
        st.metric("Initial investment total (USD)", f"{initial_invest_total:,.0f}")
    with kpi2:
        y1 = df_annual[df_annual["Year_Number"] == 1]
        if not y1.empty:
            st.metric("Year 1 net after CAPEX", f"{y1['Net_After_CAPEX'].iloc[0]:,.0f}")
        else:
            st.metric("Year 1 net after CAPEX", "n/a")
    with kpi3:
        y5 = df_annual[df_annual["Year_Number"] == 5]
        if not y5.empty:
            st.metric("Year 5 net after CAPEX", f"{y5['Net_After_CAPEX'].iloc[0]:,.0f}")
        else:
            st.metric("Year 5 net after CAPEX", "n/a")
    with kpi4:
        if be_month_index is not None:
            st.metric(
                "Break-even month (cumulative ≥ 0)",
                f"Month {be_month_index} – Year {be_year_number} ({be_calendar_year})",
            )
        else:
            st.metric("Break-even month", "Not reached within horizon")

    st.markdown("---")
    st.markdown("#### Quick visuals")

    c1, c2 = st.columns(2)
    with c1:
        st.bar_chart(
            df_annual.set_index("Calendar_Year")["Net_After_CAPEX"],
        )
    with c2:
        st.bar_chart(
            df_annual.set_index("Calendar_Year")["Total_Revenue"],
        )

    st.caption(
        "All calculations follow the structure of the original Excel model "
        "(Inputs → Initial_Investment / Monthly_OPEX / Pricing → Cash_Flow_Monthly → Cash_Flow_Annual → Dashboard)."
    )
