import calendar
from datetime import date, datetime, time, timedelta
import os
import pandas as pd
import streamlit as st

CSV_FILE = "sleep_log.csv"
COLUMNS = [
    "날짜",
    "취침시간",
    "기상시간",
    "수면시간(시간)",
    "만족도(1-5)",
    "낮잠(분)",
    "시험일",
    "메모",
]


def format_duration(minutes):
  hours = minutes // 60
  mins = minutes % 60
  if mins == 0:
    return f"{hours}시간"
  return f"{hours}시간 {mins}분"


def calculate_sleep_hours(bed_t, wake_t):
  today = date.today()
  bed_dt = datetime.combine(today, bed_t)
  wake_dt = datetime.combine(today, wake_t)
  if wake_dt <= bed_dt:
    wake_dt += timedelta(days=1)
  diff_minutes = (wake_dt - bed_dt).total_seconds() / 60
  return round(diff_minutes / 60, 2)


def load_data():
  if os.path.exists(CSV_FILE):
    try:
      df = pd.read_csv(CSV_FILE)
      if not df.empty:
        df["날짜"] = pd.to_datetime(df["날짜"]).dt.date
      return df
    except Exception:
      return pd.DataFrame(columns=COLUMNS)
  return pd.DataFrame(columns=COLUMNS)


def save_entry(new_row):
  df = load_data()
  target_date = new_row["날짜"]
  if not df.empty:
    df = df[df["날짜"] != target_date]
  new_df = pd.DataFrame([new_row])
  df = pd.concat([df, new_df], ignore_index=True)
  df = df.sort_values(by="날짜", ascending=True)
  df.to_csv(CSV_FILE, index=False, encoding="utf-8-sig")
  return df


def render_calendar(df, year, month):
  cal = calendar.Calendar(firstweekday=6)
  month_days = cal.monthdayscalendar(year, month)

  day_map = {}
  if not df.empty:
    for _, row in df.iterrows():
      d = row["날짜"]
      if d.year == year and d.month == month:
        day_map[d.day] = row

  html = (
      "<table style='width:100%; border-collapse:collapse; text-align:center;'>"
  )
  html += "<tr style='background-color:#f0f2f6;'>"
  for day_name in ["일", "월", "화", "수", "목", "금", "토"]:
    html += f"<th style='padding:8px; border:1px solid #ddd;'>{day_name}</th>"
  html += "</tr>"

  for week in month_days:
    html += "<tr>"
    for day in week:
      if day == 0:
        html += (
            "<td style='padding:8px; border:1px solid #ddd;"
            " background-color:#fafafa;'></td>"
        )
      elif day in day_map:
        row = day_map[day]
        hrs = row["수면시간(시간)"]
        score = int(row["만족도(1-5)"])
        if hrs >= 7.5:
          bg = "#d4edda"
          icon = "🟢"
        elif hrs >= 6.0:
          bg = "#fff3cd"
          icon = "🟡"
        else:
          bg = "#f8d7da"
          icon = "🔴"
        html += (
            f"<td style='padding:8px; border:1px solid #ddd;"
            f" background-color:{bg};'><b>{day}</b><br><span"
            f" style='font-size:12px;'>{icon} {hrs}h<br>⭐{score}</span></td>"
        )
      else:
        html += (
            f"<td style='padding:8px; border:1px solid #ddd;'><b>{day}</b><br>"
            "<span style='font-size:11px; color:#aaa;'>-</span></td>"
        )
    html += "</tr>"
  html += "</table>"
  st.markdown(html, unsafe_allow_html=True)


def analyze_sleep_pattern(df):
  if df.empty or len(df) < 2:
    st.info("수면 패턴을 분석하려면 최소 **2일 이상의 수면 기록**이 필요합니다.")
    return

  avg_sleep = df["수면시간(시간)"].mean()
  avg_score = df["만족도(1-5)"].mean()
  good_days = len(df[df["수면시간(시간)"] >= 7.5])
  good_ratio = (good_days / len(df)) * 100

  bed_minutes = []
  for t_str in df["취침시간"]:
    try:
      t = datetime.strptime(str(t_str), "%H:%M").time()
      mins = t.hour * 60 + t.minute
      if mins < 12 * 60:
        mins += 24 * 60
      bed_minutes.append(mins)
    except Exception:
      pass

  avg_bed_str = "-"
  if bed_minutes:
    avg_b = int(sum(bed_minutes) / len(bed_minutes)) % (24 * 60)
    avg_bed_str = f"{avg_b // 60:02d}:{avg_b % 60:02d}"

  st.markdown("#### 나의 수면 성향 리포트")
  col1, col2, col3 = st.columns(3)
  col1.metric("평균 수면 시간", f"{avg_sleep:.1f}시간")
  col2.metric("평균 취침 시각", avg_bed_str)
  col3.metric("충분한 수면 비율(7.5h+)", f"{good_ratio:.0f}%")

  st.markdown("#### 나에게 맞는 수면 습관 추천")
  if avg_sleep < 6.5:
    st.success(
        "**수면 부족 주의:** 평균 수면 시간이 6.5시간 미만입니다. 취침 시간을"
        " 30분~1시간만 앞당겨 보세요."
    )
  elif 6.5 <= avg_sleep < 7.5:
    st.success(
        "**조금만 더 자면 완벽!** 렘수면 주기에 맞춰 7시간 30분을 채우면"
        " 아침이 훨씬 개운합니다."
    )
  else:
    st.success(
        "**훌륭한 수면 시간:** 권장 수면 시간인 7.5시간 이상을 잘 유지하고"
        " 있습니다."
    )

  if bed_minutes and (max(bed_minutes) - min(bed_minutes)) >= 90:
    st.success(
        "**취침 시간 편차가 큼:** 가장 일찍 잔 날과 늦게 잔 날의 차이가 1시간"
        " 30분 이상입니다. 일정한 시간에 자야 피로가 덜합니다."
    )
  elif bed_minutes:
    st.success(
        "**규칙적인 취침 습관:** 매일 비슷한 시간에 잠들고 있어 생체 리듬이"
        " 매우 안정적입니다."
    )

  if avg_score < 3.0:
    st.success(
        "**수면의 질 개선 필요:** 만족도가 낮은 편입니다. 자기 전 30분"
        " 스마트폰 멀리하기를 실천해 보세요."
    )

  if "낮잠(분)" in df.columns and df["낮잠(분)"].mean() > 40:
    st.success(
        "**낮잠 길이 조절:** 평균 낮잠 시간이 40분을 넘습니다. 밤잠에"
        " 방해되지 않게 20분 파워 낮잠을 추천합니다."
    )


def main():
  st.set_page_config(page_title="렘수면 & 수면 트래커", page_icon="🌙")

  cycle_minutes = 90
  fall_asleep_minutes = 15

  st.title("🌙 렘수면 계산기 & 수면 기록 분석기")

  menu = st.sidebar.radio(
      "메뉴 이동",
      [
          "1. 수면 계산기",
          "2. 수면 기록 & 엑셀 저장",
          "3. 캘린더 보기",
          "4. 그래프 & 패턴 분석",
      ],
  )

  if menu == "1. 수면 계산기":
    st.info(
        "※ 모든 밤잠 계산에는 잠드는 평균 시간"
        f"({fall_asleep_minutes}분)이 자동으로 반영됩니다."
    )
    exam_mode = st.checkbox(
        "시험 기간 모드 켜기 (충분한 수면 위주로 추천)", value=False
    )
    if exam_mode:
      st.warning(
          "기억력을 오래 유지하려면 최소 **5주기(7시간 30분)** 이상 자는"
          " 것이 좋습니다."
      )

    st.markdown("---")
    choice = st.radio(
        "원하는 계산 방식을 선택하세요:",
        [
            "1. 취침 시간 입력 → 일어나야 하는 시간 계산",
            "2. 일어나야 하는 시간 입력 → 취침 시간 계산",
            "3. 낮잠 시간 계산 (깔끔하게 깨는 시간)",
            "4. 시험 기간 맞춤 수면 스케줄 (다음 날 시험 시간 기준)",
        ],
    )
    st.markdown("---")

    if choice.startswith("1."):
      selected_time = st.time_input(
          "취침 시간을 입력하세요:", value=time(23, 30)
      )
      if st.button("기상 시간 계산하기"):
        bed_time = datetime.combine(datetime.today(), selected_time)
        st.subheader(
            f"[{selected_time.strftime('%H:%M')} 취침 기준] 일어나야 하는 시간"
        )
        for cycles in range(3, 7):
          actual_sleep_minutes = cycle_minutes * cycles
          wake_time = bed_time + timedelta(
              minutes=fall_asleep_minutes + actual_sleep_minutes
          )
          text = (
              f"**{wake_time.strftime('%H:%M')}**에 일어나기 → 실제 수면"
              f" 시간: {format_duration(actual_sleep_minutes)} ({cycles}주기)"
          )
          if exam_mode and cycles >= 5:
            st.success(f"[시험 기간 강력 추천] {text}")
          elif exam_mode and cycles <= 4:
            st.warning(f"[수면 부족 주의] {text}")
          else:
            st.success(text)

    elif choice.startswith("2."):
      selected_time = st.time_input(
          "일어나야 하는 시간을 입력하세요:", value=time(7, 0)
      )
      if st.button("취침 시간 계산하기"):
        wake_time = datetime.combine(datetime.today(), selected_time)
        st.subheader(
            f"[{selected_time.strftime('%H:%M')} 기상 기준] 추천 취침 시간"
        )
        for cycles in range(6, 2, -1):
          actual_sleep_minutes = cycle_minutes * cycles
          bed_time = wake_time - timedelta(
              minutes=fall_asleep_minutes + actual_sleep_minutes
          )
          text = (
              f"**{bed_time.strftime('%H:%M')}**에 취침하기 → 실제 수면 시간:"
              f" {format_duration(actual_sleep_minutes)} ({cycles}주기)"
          )
          if exam_mode and cycles >= 5:
            st.success(f"[시험 기간 강력 추천] {text}")
          elif exam_mode and cycles <= 4:
            st.warning(f"[수면 부족 주의] {text}")
          else:
            st.success(text)

    elif choice.startswith("3."):
      now_time = datetime.now().time()
      nap_start = st.time_input(
          "낮잠 시작 시간을 입력하세요:",
          value=time(now_time.hour, now_time.minute),
      )
      nap_fall_asleep = st.slider(
          "낮잠 들 때까지 걸리는 시간 (분):", 0, 20, 5
      )
      if st.button("알람 맞출 시간 계산하기"):
        start_dt = datetime.combine(datetime.today(), nap_start)
        st.subheader(
            f"[{nap_start.strftime('%H:%M')} 낮잠 시작 기준] 깔끔하게 깨는"
            " 알람 시간"
        )
        nap_options = [
            (
                20,
                "파워 낮잠 (20분)",
                "깊은 잠에 들기 전에 깨서 피로가 풀리고 머리가 맑아집니다.",
            ),
            (
                30,
                "짧은 회복 낮잠 (30분)",
                "집중력을 회복하기 좋지만 깬 직후 약간 멍할 수 있습니다.",
            ),
            (
                90,
                "풀 사이클 낮잠 (90분)",
                "수면 1주기를 완전히 돌아 개운합니다. 오후 3시 이전 권장.",
            ),
        ]
        for mins, title, desc in nap_options:
          wake_dt = start_dt + timedelta(minutes=nap_fall_asleep + mins)
          st.success(
              f"**{wake_dt.strftime('%H:%M')}**에 일어나기 — **{title}** /"
              f" {desc}"
          )

    elif choice.startswith("4."):
      exam_start = st.time_input(
          "다음 날 첫 시험 시작 시간을 입력하세요:", value=time(9, 0)
      )
      wake_buffer = st.radio(
          "뇌를 깨우는 여유 시간 선택:",
          [
              "시험 3시간 전 기상 (가장 이상적)",
              "시험 2시간 30분 전 기상 (추천)",
          ],
      )
      if st.button("시험 최적화 수면 스케줄 보기"):
        exam_dt = datetime.combine(datetime.today(), exam_start)
        buffer_minutes = 180 if "3시간" in wake_buffer else 150
        best_wake_dt = exam_dt - timedelta(minutes=buffer_minutes)
        st.subheader(
            f"[{exam_start.strftime('%H:%M')} 시험 기준] 뇌 활성화 맞춤 스케줄"
        )
        st.info(
            "뇌가 완전히 깨어나려면 기상 후 2~3시간이 필요합니다."
            f" **{best_wake_dt.strftime('%H:%M')}** 기상을 목표로 잡았습니다."
        )
        for cycles, label in [
            (6, "최상의 컨디션 (9시간)"),
            (5, "시험 기간 표준 추천 (7시간 30분)"),
            (4, "최소 방어선 (6시간)"),
        ]:
          total_minutes = fall_asleep_minutes + (cycle_minutes * cycles)
          bed_dt = best_wake_dt - timedelta(minutes=total_minutes)
          if cycles >= 5:
            st.success(
                f"**{bed_dt.strftime('%H:%M')}** 취침 →"
                f" **{best_wake_dt.strftime('%H:%M')}** 기상 ({label})"
            )
          else:
            st.warning(
                f"**{bed_dt.strftime('%H:%M')}** 취침 →"
                f" **{best_wake_dt.strftime('%H:%M')}** 기상 ({label})"
            )

  elif menu == "2. 수면 기록 & 엑셀 저장":
    st.subheader("오늘의 수면 기록하기")
    with st.form("sleep_record_form"):
      col1, col2 = st.columns(2)
      with col1:
        log_date = st.date_input("날짜 (기상일 기준)", value=date.today())
        bed_input = st.time_input("취침 시간", value=time(23, 30))
        wake_input = st.time_input("기상 시간", value=time(7, 0))
      with col2:
        satisfaction = st.slider("수면 만족도 (1: 피곤 ~ 5: 개운)", 1, 5, 4)
        nap_mins = st.number_input(
            "낮잠 시간 (분)", min_value=0, max_value=300, value=0, step=10
        )
        is_exam = st.checkbox("시험일/중요한 날이었음")
      memo = st.text_input("메모 (예: 자기 전 스마트폰 덜 봄, 커피 마심 등)")
      submitted = st.form_submit_button("기록 저장하기")

      if submitted:
        sleep_hrs = calculate_sleep_hours(bed_input, wake_input)
        new_row = {
            "날짜": log_date,
            "취침시간": bed_input.strftime("%H:%M"),
            "기상시간": wake_input.strftime("%H:%M"),
            "수면시간(시간)": sleep_hrs,
            "만족도(1-5)": satisfaction,
            "낮잠(분)": nap_mins,
            "시험일": "O" if is_exam else "X",
            "메모": memo,
        }
        save_entry(new_row)
        st.success(
            f"{log_date} 기록이 저장되었습니다! (총 수면 시간:"
            f" **{sleep_hrs}시간**)"
        )

    st.markdown("---")
    st.subheader("저장된 전체 수면 기록")
    df_all = load_data()
    if not df_all.empty:
      st.dataframe(df_all.sort_values(by="날짜", ascending=False))
      csv_bytes = df_all.to_csv(index=False, encoding="utf-8-sig").encode(
          "utf-8-sig"
      )
      st.download_button(
          label="엑셀(CSV) 파일로 다운로드",
          data=csv_bytes,
          file_name="my_sleep_log.csv",
          mime="text/csv",
      )
    else:
      st.info("아직 저장된 수면 기록이 없습니다.")

  elif menu == "3. 캘린더 보기":
    st.subheader("월별 수면 캘린더")
    st.caption(
        "🟢 7.5시간 이상 (충분) | 🟡 6~7.5시간 (보통) | 🔴 6시간 미만 (부족)"
    )
    col_y, col_m = st.columns(2)
    today = date.today()
    with col_y:
      sel_year = st.number_input(
          "연도", min_value=2020, max_value=2030, value=today.year
      )
    with col_m:
      sel_month = st.selectbox("월", list(range(1, 13)), index=today.month - 1)
    df_cal = load_data()
    render_calendar(df_cal, int(sel_year), int(sel_month))

  elif menu == "4. 그래프 & 패턴 분석":
    st.subheader("기간별 수면 그래프")
    df_stats = load_data()
    if df_stats.empty:
      st.info(
          "그래프를 보려면 **[2. 수면 기록 & 엑셀 저장]** 메뉴에서 먼저 기록을"
          " 입력해 주세요."
      )
    else:
      period = st.radio(
          "조회 기간 선택:",
          ["최근 1주일 (7일)", "최근 1개월 (30일)", "최근 1년 (365일)"],
      )
      days_map = {
          "최근 1주일 (7일)": 7,
          "최근 1개월 (30일)": 30,
          "최근 1년 (365일)": 365,
      }
      cutoff_date = date.today() - timedelta(days=days_map[period])
      filtered_df = df_stats[df_stats["날짜"] >= cutoff_date].copy()

      if filtered_df.empty:
        st.warning(f"{period} 내에 기록된 데이터가 없습니다.")
      else:
        chart_df = filtered_df.copy()
        chart_df["날짜문자"] = chart_df["날짜"].astype(str)
        chart_df = chart_df.set_index("날짜문자")

        st.markdown("##### 일별 수면 시간 (시간)")
        st.bar_chart(chart_df["수면시간(시간)"])

        st.markdown("##### 일별 수면 만족도 (1~5점)")
        st.line_chart(chart_df["만족도(1-5)"])

        st.markdown("---")
        analyze_sleep_pattern(filtered_df)


if __name__ == "__main__":
  main()
