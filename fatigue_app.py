import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import date, timedelta
import numpy as np

st.set_page_config(page_title="MOS Fatigue Management", layout="wide")
st.title("Mapped Out Solutions Fatigue Management App")
st.markdown("**Privacy-first tool for rail and mining – Empowering workers, informing safer rosters**")

# Session state
if "logs" not in st.session_state:
    st.session_state.logs = []
if "current_roster" not in st.session_state:
    st.session_state.current_roster = "7/7 Rotating Workforce"
if "streak" not in st.session_state:
    st.session_state.streak = 31
if "points" not in st.session_state:
    st.session_state.points = 310

# Pre-load March 2026 dummy logs for a 7/7 workforce employee (with stress)
if len(st.session_state.logs) == 0:
    march_dates = [date(2026, 3, 1) + timedelta(days=i) for i in range(31)]
    for i, d in enumerate(march_dates):
        cycle_day = (i % 7) + 1
        is_night = (i // 7) % 2 == 1
        fatigue = round(5.0 + (cycle_day * 0.6) + (2.5 if is_night and cycle_day == 2 else 1.8 if is_night else 0) + np.random.normal(0, 0.8), 1)
        fatigue = min(max(fatigue, 1.0), 10.0)
        sleep_h = round(7.0 - (1.2 if is_night else 0.4) - (cycle_day > 5) * 0.6, 1)
        stress = round(4.0 + (cycle_day * 0.5) + (3.0 if is_night and cycle_day == 2 else 1.5 if is_night else 0) + np.random.normal(0, 0.9), 1)
        stress = min(max(stress, 1.0), 10.0)
        st.session_state.logs.append({
            "date": d, "fatigue": fatigue, "sleep_hours": sleep_h,
            "commute_min": 45 if is_night else 30, "mood": 3 if fatigue > 7 else 4,
            "stress": stress
        })

# Generate adjusted dummy management data
if "dummy_df" not in st.session_state:
    np.random.seed(42)
    num_employees = 500
    days = 31
    dates = [date(2026, 3, 1) + timedelta(days=i) for i in range(days)]
    data = []
    for emp_id in range(num_employees):
        if emp_id < 300:
            roster = '9-Day Fortnight Staff'
        elif emp_id < 400:
            roster = '5/2 Staff'
        else:
            roster = '7/7 Rotating Workforce'
        
        for day_idx, d in enumerate(dates):
            weekday = d.weekday()
            week_in_fortnight = (day_idx // 7) % 2
            
            if roster in ['9-Day Fortnight Staff', '5/2 Staff']:
                if roster == '9-Day Fortnight Staff':
                    if week_in_fortnight == 0:  # 5/2 week (Mon-Fri)
                        is_working = weekday <= 4
                        cycle_day = weekday + 1 if is_working else 0
                    else:  # 4/3 week (Mon-Thu)
                        is_working = weekday <= 3
                        cycle_day = weekday + 1 if is_working else 0
                else:
                    is_working = weekday <= 4
                    cycle_day = weekday + 1 if is_working else 0
                shift_type = 'Day' if is_working else 'Off'
                is_night = False
            else:
                block = day_idx // 7
                days_into = day_idx % 7
                is_night_block = block % 2 == 1
                is_night = is_night_block
                shift_type = 'Night' if is_night else 'Day'
                cycle_day = days_into + 1
                is_working = True
            
            base_fatigue = np.random.normal(5.0, 1.0)
            base_stress = np.random.normal(4.5, 1.2)
            
            # Fatigue adjustments
            if roster == '9-Day Fortnight Staff':
                if cycle_day > 0:
                    if week_in_fortnight == 0:  # 5/2 week
                        base_fatigue += 1.1 * (cycle_day / 5)   # 6-6.5 range
                    else:  # 4/3 week
                        base_fatigue += 0.08 * (cycle_day / 4)  # minimal
            elif roster == '5/2 Staff':
                base_fatigue += 0.85 * (cycle_day / 5)  # 6-6.5 overall
            else:  # 7/7
                if is_night:
                    if cycle_day == 2:
                        base_fatigue += 2.4
                    elif cycle_day > 2:
                        base_fatigue += 2.4 - 0.38 * (cycle_day - 2)
                    else:
                        base_fatigue += 0.9
                else:
                    base_fatigue += 0.48 * cycle_day
            if is_night:
                base_fatigue += 1.2
            
            fatigue = min(max(round(base_fatigue + np.random.normal(0, 0.7), 1), 1.0), 10.0)
            
            # Stress adjustments
            if roster == '9-Day Fortnight Staff':
                base_stress += 1.5 + 0.1 * cycle_day
                if weekday == 1:  # Tuesday peak
                    base_stress += 1.8
            elif roster == '5/2 Staff':
                base_stress += 0.7 * (cycle_day / 5)
            else:  # 7/7 - lowered
                if is_night:
                    if cycle_day == 2:
                        base_stress += 2.1
                    elif cycle_day > 2:
                        base_stress += 2.1 - 0.45 * (cycle_day - 2)
                    else:
                        base_stress += 0.2
                else:
                    base_stress += 0.35 * cycle_day - 1.0
            if is_night:
                base_stress += 0.8 - 1.0
            
            stress = min(max(round(base_stress + np.random.normal(0, 0.8), 1), 1.0), 10.0)
            
            sleep = round(np.random.normal(7.1, 0.8), 1)
            if is_night:
                sleep = max(4.5, sleep - 1.6)
            if cycle_day > 5 and roster != '9-Day Fortnight Staff':
                sleep = max(5.0, sleep - 0.6)
            
            data.append({
                'employee_id': f'E{emp_id:04d}',
                'date': d.strftime('%Y-%m-%d'),
                'roster_type': roster,
                'fatigue_score': fatigue,
                'stress_level': stress,
                'sleep_hours': sleep,
                'shift_type': shift_type,
                'cycle_day': cycle_day if is_working else 0,
                'is_working': is_working,
                'is_night': is_night,
                'weekday': weekday
            })
    st.session_state.dummy_df = pd.DataFrame(data)

# Sidebar
page = st.sidebar.selectbox("Navigate", 
    ["Onboarding & Dashboard", "Log Daily Fatigue", "View Trends", 
     "Risk Assessment & Recommendations", "Education Hub", 
     "Management Insights (Anonymised)"])

if page == "Onboarding & Dashboard":
    st.header("Welcome to the Fatigue Management App")
    st.write("Select your roster type below to see how the app would appear for different users. The 7/7 Rotating Workforce example includes full March 2026 dummy data.")
    
    selected_roster = st.selectbox(
        "Choose Roster Type for Demonstration",
        ["7/7 Rotating Workforce", "9-Day Fortnight Staff", "5/2 Staff", "Custom"],
        index=0
    )
    
    if st.button("Set Roster and Refresh Demo"):
        st.session_state.current_roster = selected_roster
        st.success(f"Roster set to {selected_roster}. Switch tabs to see updated views.")
    
    st.write(f"**Current Demo Roster**: {st.session_state.current_roster}")
    st.metric("Logging Streak (7/7 example)", "31 days")
    st.metric("Points Earned (7/7 example)", "310")

elif page == "Log Daily Fatigue":
    st.header("Daily Fatigue Logging")
    today = date.today()
    fatigue = st.slider("Fatigue level (1 = Fully alert, 10 = Completely exhausted)", 1, 10, 6)
    stress = st.slider("Stress level (1 = low stress, 10 = high stress, optional)", 1, 10, 4)
    sleep_hours = st.number_input("Hours slept last night (optional)", 0, 24, 6)
    commute_min = st.number_input("Commute time in minutes (optional)", 0, 300, 45)
    mood = st.slider("Mood (1-5, optional)", 1, 5, 3)
    if st.button("Submit Log"):
        st.session_state.logs.append({"date": today, "fatigue": fatigue, "stress": stress, "sleep_hours": sleep_hours, "commute_min": commute_min, "mood": mood})
        st.session_state.streak += 1
        st.session_state.points += 10
        st.success("Log saved.")

elif page == "View Trends":
    st.header("Your Fatigue Trends – March 2026 (7/7 Example)")
    df_p = pd.DataFrame(st.session_state.logs)
    fig = px.line(df_p, x="date", y=["fatigue", "stress"], title="Fatigue and Stress Over March 2026", markers=True)
    st.plotly_chart(fig)
    st.write(f"Average fatigue this month: {df_p['fatigue'].mean():.1f}/10 | Average stress: {df_p['stress'].mean():.1f}/10")

elif page == "Risk Assessment & Recommendations":
    st.header("Your Fatigue Risk Assessment – 7/7 Rotating Workforce")
    if st.session_state.logs:
        latest = st.session_state.logs[-1]
        score = latest["fatigue"] * 8
        if latest["sleep_hours"] < 6: score += 25
        if latest.get("commute_min", 0) > 60: score += 15
        if latest.get("stress", 4) > 7: score += 20
        if latest["mood"] < 3: score += 15
        risk_level = "Low" if score < 40 else "Moderate" if score < 70 else "High"
        st.metric("Current Risk Score", f"{int(score)}/100 – {risk_level}")
        st.subheader("Personalised Recommendations for 7/7 Rosters")
        st.write("• **Extra Sleep**: Prioritise 8–9 hours on your first two days off. Use blackout curtains and earplugs.")
        st.write("• **Good Quality Food**: Eat light, high-protein meals (eggs, chicken, nuts) during night shifts. Avoid heavy carbs before sleep.")
        st.write("• **Hydration & Naps**: Stay well hydrated. Take a 20-minute power nap before night shifts when possible.")
        st.write("• **Journey Management**: After night shifts, plan a rest break during your commute or car-pool with a colleague.")
        if latest.get("stress", 4) > 7:
            st.write("• **Stress Management**: Try 5 minutes of deep breathing or a short walk on your break. Consider speaking with your supervisor or Employee Assistance Programme.")
        if risk_level == "High":
            st.write("**Immediate Action**: Consider speaking with your supervisor about additional recovery time this block.")

elif page == "Education Hub":
    st.header("Education Hub – Practical Tips for Shift Workers")
    st.subheader("Sleep Hygiene")
    st.write("Consistent routines and a dark, cool room improve recovery on 7/7 rosters.")
    st.subheader("Nutrition for Long Rosters")
    st.write("Light protein-rich meals help maintain alertness on night shifts.")
    st.subheader("Dummy Useful Links (Australian Focused)")
    st.markdown("- [Sleep Health Foundation – Shift Work Tips](https://www.sleephealthfoundation.org.au)")
    st.markdown("- [Rail Safety – Fatigue Management Guidelines](https://www.onrsr.com.au)")
    st.markdown("- [Mining Safety Queensland – QGN16 Fatigue Guidance](https://www.resources.qld.gov.au)")
    st.subheader("Real User Stories")
    st.write("**User Story 1 (Rail Driver, 7/7)**: 'Since logging daily I realised my fatigue spiked on night 2. Now I plan a proper nap and feel much safer on the drive home.'")
    st.write("**User Story 2 (Mining Operator)**: 'The 9-day fortnight option showed me how much better I recover with the extra days off. My average fatigue dropped by almost 2 points.'")

elif page == "Management Insights (Anonymised)":
    st.header("Management Dashboard – Anonymised Insights")
    st.markdown("**March 2026 data from 500 employees** – 9-day fortnight split shown with Tuesday stress spike.")
    df = st.session_state.dummy_df
    working_df = df[df['is_working']].copy()
    working_df['row_label'] = working_df.apply(
        lambda row: f"{row['roster_type']} – {row['shift_type']}", axis=1
    )
    
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Overall Avg Fatigue", f"{df['fatigue_score'].mean():.1f}/10")
    with col2:
        st.metric("Overall Avg Stress", f"{df['stress_level'].mean():.1f}/10")
    with col3:
        st.metric("9-Day Fortnight Avg Fatigue", f"{df[df['roster_type']=='9-Day Fortnight Staff']['fatigue_score'].mean():.1f}/10")
    with col4:
        st.metric("9-Day Fortnight Avg Stress (Tue peak)", f"{df[df['roster_type']=='9-Day Fortnight Staff']['stress_level'].mean():.1f}/10")
    
    st.subheader("Fatigue Heatmap by Roster & Shift Type")
    pivot_fatigue = working_df.pivot_table(values='fatigue_score', index='row_label', columns='cycle_day', aggfunc='mean')
    fig_fatigue = px.imshow(pivot_fatigue, text_auto=".1f", aspect="auto", color_continuous_scale="RdYlBu_r",
                            title="Average Fatigue Score")
    fig_fatigue.update_xaxes(side="top", title="Cycle Day")
    fig_fatigue.update_yaxes(title="Roster & Shift")
    st.plotly_chart(fig_fatigue, use_container_width=True)
    
    st.subheader("Stress Heatmap by Roster & Shift Type")
    pivot_stress = working_df.pivot_table(values='stress_level', index='row_label', columns='cycle_day', aggfunc='mean')
    fig_stress = px.imshow(pivot_stress, text_auto=".1f", aspect="auto", color_continuous_scale="RdYlBu_r",
                           title="Average Stress Level (deeper red = higher stress)")
    fig_stress.update_xaxes(side="top", title="Cycle Day")
    fig_stress.update_yaxes(title="Roster & Shift")
    st.plotly_chart(fig_stress, use_container_width=True)
    
    st.subheader("Fatigue vs Stress Overlay Graphs")
    
    # 7/7 Overlay (unchanged)
    st.write("**7/7 Rotating Workforce**")
    nights_df = df[(df['roster_type'] == '7/7 Rotating Workforce')]
    trend7 = nights_df.groupby('cycle_day')[['fatigue_score', 'stress_level']].mean().reset_index()
    fig7 = px.line(trend7, x='cycle_day', y=['fatigue_score', 'stress_level'], markers=True,
                   title="7/7 Fatigue and Stress Correlation",
                   labels={"value": "Score", "cycle_day": "Cycle Day"})
    fig7.update_layout(yaxis_range=[3, 10])
    st.plotly_chart(fig7, use_container_width=True)
    
    # 5/2 Staff Overlay
    st.write("**5/2 Staff**")
    df52 = df[df['roster_type'] == '5/2 Staff']
    trend52 = df52.groupby('cycle_day')[['fatigue_score', 'stress_level']].mean().reset_index()
    fig52 = px.line(trend52, x='cycle_day', y=['fatigue_score', 'stress_level'], markers=True,
                    title="5/2 Staff Fatigue and Stress",
                    labels={"value": "Score", "cycle_day": "Cycle Day"})
    fig52.update_layout(yaxis_range=[3, 10])
    st.plotly_chart(fig52, use_container_width=True)
    
    # 9-Day Fortnight Overlay (with Tuesday stress spike highlighted)
    st.write("**9-Day Fortnight Staff**")
    df9 = df[df['roster_type'] == '9-Day Fortnight Staff']
    trend9 = df9.groupby('cycle_day')[['fatigue_score', 'stress_level']].mean().reset_index()
    fig9 = px.line(trend9, x='cycle_day', y=['fatigue_score', 'stress_level'], markers=True,
                   title="9-Day Fortnight – Clear Tuesday Stress Spike",
                   labels={"value": "Score", "cycle_day": "Cycle Day"})
    fig9.update_layout(yaxis_range=[3, 10])
    st.plotly_chart(fig9, use_container_width=True)
    
    st.subheader("Key Insights – Demo Highlights")
    st.write("• **9-Day Fortnight**: 5/2 week fatigue 6–6.5; 4/3 week minimal tiredness – clear recovery benefit.")
    st.write("• **5/2 Staff**: Steady fatigue in 6–6.5 range.")
    st.write("• **7/7 Workforce**: Stress lowered overall; fatigue spikes on night 2.")
    st.write("• **9-Day Fortnight Stress**: Elevated with clear Tuesday peak – potential indicator of management pressure or tight early-week deadlines.")
    st.write("**HR / Leadership Pickup**: The Tuesday stress spike on the low-fatigue 9-day roster graphically highlights possible leadership or scheduling pressure. Perfect for discussion with senior teams.")

st.sidebar.success("Prototype v0.10-final – Complete with all requested overlay graphs")
st.sidebar.info("Management Insights now includes three overlay graphs showing the Tuesday stress spike.")