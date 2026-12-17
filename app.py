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
  """자정을 넘는 수면 시간도 정확히 계산합니다."""
  today = date.today()
  bed_dt = datetime.combine(today, bed_t)
  wake_dt = datetime.combine(today, wake_t)
  if wake_dt <= bed_dt:
    wake_dt += timedelta(days=1)
  diff_minutes = (wake_dt - bed_dt).total_seconds() / 60
  return round(diff_minutes / 60, 2)


def load_data():
  """저장된 CSV 파일을 불러오거나 새로 생성합니다."""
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
  """새 기록을 CSV 파일에 자동 저장합니다 (같은 날짜가 있으면 최신 값으로 업데이트)."""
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
  """월별 수면 기록을 달력 HTML로 깔끔하게 표시합니다."""
  cal = calendar.Calendar(firstweekday=6)  # 일요일 시작
  month_days = cal.monthdayscalendar(year, month)

  day_map = {}
  if not df.empty:
    for _, row in df.iterrows():
      d = row["날짜"]
      if d.year == year and d.month == month:
        day_map[d.day] = row

  html = "<table style='width:100%; border-collapse:collapse; text-align:center;'>"
  html += "<tr style='background-color:#f0f2f6;'>"
  for day_name in ["일", "월", "화", "수", "목", "금", "토"]:
    html += f"<th style='padding:8px; border:1px solid #ddd;'>{day_name}</th>"
  html += "</tr>"

  for week in month_days:
    html += "<tr>"
    for day in week:
      if day == 0:
        html += "<td style='padding:8px; border:1px solid #ddd; background-color:#fafafa;'></td>"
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
            f"<td style='padding:8px; border:1px solid #ddd; background-color:{bg};'>"
            f"<b>{day}</b><br><span style='font-size:12px;'>{icon} {hrs}h<br>⭐{score}</span></td>"
        )
      else:
        html += f"<td style='padding:8px; border:1px solid #ddd;'><b>{day}</b><br><span style='font-size:11px; color:#aaa;'>-</span></td>"
    html += "</tr>"
  html += "</table>"
  st.markdown(html, unsafe_allow_html=True)


def analyze_sleep_pattern(df):
  """사용자의 수면 기록을 분석해 맞춤형 수면 습관을 제안합니다."""
  if df.empty or len(df) < 2:
    st.info("수면 패턴을 분석하려면 최소 **2일 이상의 수면 기록**이 필요합니다. 꾸준히 기록해 보세요!")
    return

  avg_sleep = df["수면시간(시간)"].mean()
  avg_score = df["만족도(1-5)"].mean()
  good_days = len(df[df["수면시간(시간)"] >= 7.5])
  good_ratio = (good_days / len(df)) * 100

  # 평균 취침 시각 계산 (자정 이후 새벽 취침은 24시간을 더해 평균 계산)
  bed_minutes = []
  for t_str in df["취침시간"]:
    try:
      t = datetime.strptime(str(t_str), "%H:%M").time()
      mins = t.hour * 60 + t.minute
      if mins < 12 * 60:  # 오전(새벽) 취침은 24시간 더함
        mins += 24 * 60
      bed_minutes.append(mins)
    except Exception:
      pass

  avg_bed_str = "-"
  if bed_minutes:
    avg_b = int(sum(bed_minutes) / len(bed_minutes)) % (24 * 60)
    avg_bed_str = f"{avg_b // 60:02d}:{avg_b % 60:02d}"

  st.markdown("#### 🔍 나의 수면 성향 리포트")
  col1, col2, col3 = st.columns(3)
  col1.metric("평균 수면 시간", f"{avg_sleep:.1f}시간")
  col2.metric("평균 취침 시각", avg_bed_str)
  col3.metric("충분한 수면 비율(7.5h+)", f"{good_ratio:.0f}%")

  st.markdown("#### 💡 나에게 맞는 수면 습관 추천")
  tips = []

  if avg_sleep < 6.5:
    tips.append(
        "**수면 부족 주의:** 평균 수면 시간이 6.5시간 미만입니다. 기억력과 집중력이 떨어지기 쉬우므로 취침 시간을 **30분~1시간만 앞당기는 것**부터 시작해 보세요."
    )
  elif 6.5 <= avg_sleep < 7.5:
    tips.append(
        "**조금만 더 자면 완벽!** 현재 4주기(6시간)와 5주기(7시간 30분) 사이입니다. 렘수면 주기에 맞춰 **7시간 30분**을 채우면 아침이 훨씬 개운해집니다."
    )
  else:
    tips.append(
        "**훌륭한 수면 시간:** 권장 수면 시간인 7.5시간 이상을 잘 유지하고 있습니다. 이 리듬을 꾸준히 지켜주세요!"
    )

  if bed_minutes and (max(bed_minutes) - min(bed_minutes)) >= 90:
    tips.append(
        "**취침 시간 편차가 큼:** 가장 일찍 잔 날과 늦게 잔 날의 차이가 1시간 30분 이상입니다. 일정한 시간에 자야 뇌가 피로를 덜 느낍니다."
    )
  elif bed_minutes:
    tips.append(
        "**규칙적인 취침 습관:** 매일 비슷한 시간에 잠들고 있어 생체 리듬이 매우 안정적입니다."
    )

  if avg_score < 3.0:
    tips.append(
        "**수면의 질 개선 필요:** 수면 만족도가 낮은 편입니다. 자기 전 30분 스마트폰 멀리하기, 방 온도 시원하게 유지하기를 실천해 보세요."
    )

  if "낮잠(분)" in df.columns and df["낮잠(분)"].mean() > 40:
    tips.append(
        "**낮잠 길이 조절:** 평균 낮잠 시간이 40분을 넘습니다. 밤잠에 방해되지 않도록 **20분 파워 낮잠**으로 줄이는 것을 추천합니다."
    )

  for tip in tips:
    st.success(tip)


def main():
  st.set_page_config(
      page_title="렘수면 & 수면 트래커", page_icon="🌙", layout="wide"
  )

  cycle_minutes = 90
  fall_asleep_minutes = 15

  st.title("🌙 렘수면 계산기 & 수면 기록 분석기")
  st.caption(
      "수면 주기를 계산하고, 매일의 수면을 캘린더와 엑셀(CSV)에 자동 저장해 패턴을 분석해 보세요."
  )

  tab1, tab2, tab3, tab4 = st.tabs(
      ["⏰ 수면 계산기", "📝 수면 기록 & 자동 저장", "📅 캘린더 보기", "📊 그래프 & 패턴 분석"]
  )

  # ================= TAB 1: 기존 렘수면 계산기 =================
  with tab1:
    st.info(
        f"※ 안내: 모든 밤잠 계산에는 누워서 잠드는 데 걸리는 평균 시간({fall_asleep_minutes}분)이 자동으로 반영됩니다."
    )
    exam_mode = st.checkbox("📝 시험 기간 모드 켜기 (충분한 수면 위주로 추천)", value=False)
    if exam_mode:
      st.warning("💡 **시험 기간 모드 활성화!** 기억력을 오래 유지하려면 최소 **5주기(7시간 30분)** 이상 자는 것이 좋습니다.")

    st.markdown("---")
    choice = st.radio(
        "원하는 메뉴를 선택하세요:",
        [
            "1. 취침 시간 입력 → 일어나야 하는 시간 계산",
            "2. 일어나야 하는 시간 입력 → 취침 시간 계산",
            "3. 낮잠 시간 계산 (깔끔하게 깨는 시간)",
            "4. 시험 기간 맞춤 수면 스케줄 (다음 날 시험 시간 기준)",
        ],
    )
    st.markdown("---")

    if choice.startswith("1."):
      selected_time = st.time_input("취침 시간을 입력하세요:", value=time(23, 30))
      if st.button("기상 시간 계산하기"):
        bed_time = datetime.combine(datetime.today(), selected_time)
        st.subheader(f"[{selected_time.strftime('%H:%M')} 취침 기준] 일어나야 하는 시간")
        for cycles in range(3, 7):
          actual_sleep_minutes = cycle_minutes * cycles
          wake_time = bed_time + timedelta(
              minutes=fall_asleep_minutes + actual_sleep_minutes
          )
          text = f"**{wake_time.strftime('%H:%M')}**에 일어나기 → 실제 수면 시간: {format_duration(actual_sleep_minutes)} ({cycles}주기)"
          if exam_mode and cycles >= 5:
            st.success(f"⭐ [시험 기간 강력 추천] {text}")
          elif exam_mode and cycles <= 4:
            st.warning(f"⚠️ [수면 부족 주의] {text}")
          else:
            st.success(text)

    elif choice.startswith("2."):
      selected_time = st.time_input("일어나야 하는 시간을 입력하세요:", value=time(7, 0))
      if st.button("취침 시간 계산하기"):
        wake_time = datetime.combine(datetime.today(), selected_time)
        st.subheader(f"[{selected_time.strftime('%H:%M')} 기상 기준] 추천 취침 시간")
        for cycles in range(6, 2, -1):
          actual_sleep_minutes = cycle_minutes * cycles
          bed_time = wake_time - timedelta(
              minutes=fall_asleep_minutes + actual_sleep_minutes
          )
          text = f"**{bed_time.strftime('%H:%M')}**에 취침하기 → 실제 수면 시간: {format_duration(actual_sleep_minutes)} ({cycles}주기)"
          if exam_mode and cycles >= 5:
            st.success(f"⭐ [시험 기간 강력 추천] {text}")
          elif exam_mode and cycles <= 4:
            st.warning(f"⚠️ [수면 부족 주의] {text}")
          else:
            st.success(text)

    elif choice.startswith("3."):
      now_time = datetime.now().time()
      nap_start = st.time_input(
          "낮잠을 시작할 시간을 입력하세요:", value=time(now_time.hour, now_time.minute)
      )
      nap_fall_asleep = st.slider("낮잠 들 때까지 걸리는 예상 시간 (분):", 0, 20, 5)
      if st.button("알람 맞출 시간 계산하기"):
        start_dt = datetime.combine(datetime.today(), nap_start)
        st.subheader(f"[{nap_start.strftime('%H:%M')} 낮잠 시작 기준] 깔끔하게 깨는 알람 시간")
        nap_options = [
            (20, "파워 낮잠 (20분)", "깊은 잠에 들기 전에 깨서 피로가 풀리고 머리가 맑아집니다."),
            (30, "짧은 회복 낮잠 (30분)", "집중력을 회복하기 좋지만 깬 직후 약간 멍할 수 있습니다."),
            (90, "풀 사이클 낮잠 (90분)", "수면 1주기를 완전히 돌아서 매우 개운합니다. 오후 3시 이전 권장."),
        ]
        for mins, title, desc in nap_options:
          wake_dt = start_dt + timedelta(minutes=nap_fall_asleep + mins)
          st.success(f"**{wake_dt.strftime('%H:%M')}**에 일어나기 — **{title}**\n\n{desc}")

    elif choice.startswith("4."):
      exam_start = st.time_input("다음 날 첫 시험 시작 시간을 입력하세요:", value=time(9, 0))
      wake_buffer_hours = st.radio(
          "뇌를 깨우는 여유 시간 선택:",
          ["시험 3시간 전 기상 (가장 이상적)", "시험 2시간 30분 전 기상 (추천)"],
      )
      if st.button("시험 최적화 수면 스케줄 보기"):
        exam_dt = datetime.combine(datetime.today(), exam_start)
        buffer_minutes = 180 if "3시간" in wake_buffer_hours else 150
        best_wake_dt = exam_dt - timedelta(minutes=buffer_minutes)
        st.subheader(f"🎯 [{exam_start.strftime('%H:%M')} 시험 기준] 뇌 활성화 맞춤 스케줄")
        st.info(
            f"뇌가 완전히 깨어나려면 기상 후 2~3시간이 필요합니다. **{best_wake_dt.strftime('%H:%M')}** 기상을 목표로 잡았습니다!"
        )
        for cycles, label in [
            (6, "최상의 컨디션 (9시간)"),
            (5, "시험 기간 표준 추천 (7시간 30분)"),
            (4, "최소 방어선 (6시간)"),
        ]:
          total_minutes = fall_asleep_minutes + (cycle_minutes * cycles)
          bed_dt = best_wake_dt - timedelta(minutes=total_minutes)
          if cycles >= 5:
            st.success(f"⭐ **{bed_dt.strftime('%H:%M')}** 취침 → **{best_wake_dt.strftime('%H:%M')}** 기상 ({label})")
          else:
            st.warning(f"⚠️ **{bed_dt.strftime('%H:%M')}** 취침 → **{best_wake_dt.strftime('%H:%M')}** 기상 ({label})")

  # ================= TAB 2: 수면 기록 & 엑셀 자동 저장 =================
  with tab2:
    st.subheader("📝 오늘의 수면 기록하기")
    st.write("기록을 저장하면 내부 엑셀 파일(`sleep_log.csv`)과 캘린더에 **자동으로 저장**됩니다.")

    with st.form("sleep_record_form"):
      col1, col2 = st.columns(2)
      with col1:
        log_date = st.date_input("날짜 (기상일 기준)", value=date.today())
