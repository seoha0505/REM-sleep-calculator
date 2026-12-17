from datetime import datetime, time, timedelta
import streamlit as st


def format_duration(minutes):
  hours = minutes // 60
  mins = minutes % 60
  if mins == 0:
    return f"{hours}시간"
  return f"{hours}시간 {mins}분"


def main():
  st.set_page_config(page_title="렘수면 계산기", page_icon="🌙")

  cycle_minutes = 90
  fall_asleep_minutes = 15

  st.title("=== 렘수면(수면 주기) 계산기 ===")
  st.info(
      f"※ 안내: 모든 계산에는 누워서 잠드는 데 걸리는 평균 시간({fall_asleep_minutes}분)이 자동으로 반영됩니다."
  )

  st.divider()

  choice = st.radio(
      "원하는 메뉴를 선택하세요:",
      [
          "1. 취침 시간 입력 → 일어나야 하는 시간 계산",
          "2. 일어나야 하는 시간 입력 → 취침 시간 계산",
      ],
  )

  if choice.startswith("1."):
    selected_time = st.time_input(
        "취침 시간을 입력하세요 (예: 23:30):", value=time(23, 30)
    )

    if st.button("계산하기", type="primary"):
      bed_time = datetime.combine(datetime.today(), selected_time)
      st.subheader(
          f"[{selected_time.strftime('%H:%M')} 취침 기준] 잠드는 시간"
          f" {fall_asleep_minutes}분을 반영한 일어나야 하는 시간입니다:"
      )

      for cycles in range(3, 7):
        actual_sleep_minutes = cycle_minutes * cycles
        total_minutes = fall_asleep_minutes + actual_sleep_minutes
        wake_time = bed_time + timedelta(minutes=total_minutes)
        st.success(
            f"- **{wake_time.strftime('%H:%M')}**에 일어나기 → 실제 수면 시간:"
            f" {format_duration(actual_sleep_minutes)} ({cycles}주기)"
        )

  elif choice.startswith("2."):
    selected_time = st.time_input(
        "일어나야 하는 시간을 입력하세요 (예: 07:00):", value=time(7, 0)
    )

    if st.button("계산하기", type="primary"):
      wake_time = datetime.combine(datetime.today(), selected_time)
      st.subheader(
          f"[{selected_time.strftime('%H:%M')} 기상 기준] 잠드는 시간"
          f" {fall_asleep_minutes}분을 반영한 추천 취침 시간입니다:"
      )

      for cycles in range(6, 2, -1):
        actual_sleep_minutes = cycle_minutes * cycles
        total_minutes = fall_asleep_minutes + actual_sleep_minutes
        bed_time = wake_time - timedelta(minutes=total_minutes)
        st.success(
            f"- **{bed_time.strftime('%H:%M')}**에 취침하기 → 실제 수면 시간:"
            f" {format_duration(actual_sleep_minutes)} ({cycles}주기)"
        )


if __name__ == "__main__":
  main()
