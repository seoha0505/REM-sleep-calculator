from datetime import datetime, time, timedelta
import streamlit as st


def format_duration(minutes):
  hours = minutes // 60
  mins = minutes % 60
  if mins == 0:
    return f"{hours}시간"
  return f"{hours}시간 {mins}분"


def main():
  st.set_page_config(page_title="렘수면 & 시험 수면 계산기", page_icon="🌙")

  cycle_minutes = 90
  fall_asleep_minutes = 15

  st.title("🌙 렘수면 & 시험 수면 스케줄 계산기")
  st.info(
      "※ 안내: 모든 밤잠 계산에는 누워서 잠드는 데 걸리는 평균 시간"
      f"({fall_asleep_minutes}분)이 자동으로 반영됩니다."
  )

  # 구버전 호환: st.toggle 대신 st.checkbox 사용
  exam_mode = st.checkbox(
      "📝 시험 기간 모드 켜기 (충분한 수면 위주로 추천)", value=False
  )

  if exam_mode:
    st.warning(
        "💡 **시험 기간 모드 활성화!** 기억력을 오래 유지하려면 최소 **5주기(7시간 30분)** 이상"
        " 자는 것이 좋습니다."
    )

  # 구버전 호환: st.divider 대신 st.markdown("---") 사용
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

  # 1. 취침 시간 입력 -> 기상 시간 계산
  if choice.startswith("1."):
    selected_time = st.time_input(
        "취침 시간을 입력하세요 (예: 23:30):", value=time(23, 30)
    )

    if st.button("기상 시간 계산하기"):
      bed_time = datetime.combine(datetime.today(), selected_time)
      st.subheader(
          f"[{selected_time.strftime('%H:%M')} 취침 기준] 일어나야 하는 시간"
      )

      for cycles in range(3, 7):
        actual_sleep_minutes = cycle_minutes * cycles
        total_minutes = fall_asleep_minutes + actual_sleep_minutes
        wake_time = bed_time + timedelta(minutes=total_minutes)
        text = (
            f"**{wake_time.strftime('%H:%M')}**에 일어나기 → 실제 수면 시간:"
            f" {format_duration(actual_sleep_minutes)} ({cycles}주기)"
        )

        if exam_mode and cycles >= 5:
          st.success(f"⭐ [시험 기간 강력 추천] {text}")
        elif exam_mode and cycles <= 4:
          st.warning(f"⚠️ [수면 부족 주의] {text}")
        else:
          st.success(text)

  # 2. 기상 시간 입력 -> 취침 시간 계산
  elif choice.startswith("2."):
    selected_time = st.time_input(
        "일어나야 하는 시간을 입력하세요 (예: 07:00):", value=time(7, 0)
    )

    if st.button("취침 시간 계산하기"):
      wake_time = datetime.combine(datetime.today(), selected_time)
      st.subheader(
          f"[{selected_time.strftime('%H:%M')} 기상 기준] 추천 취침 시간"
      )

      for cycles in range(6, 2, -1):
        actual_sleep_minutes = cycle_minutes * cycles
        total_minutes = fall_asleep_minutes + actual_sleep_minutes
        bed_time = wake_time - timedelta(minutes=total_minutes)
        text = (
            f"**{bed_time.strftime('%H:%M')}**에 취침하기 → 실제 수면 시간:"
            f" {format_duration(actual_sleep_minutes)} ({cycles}주기)"
        )

        if exam_mode and cycles >= 5:
          st.success(f"⭐ [시험 기간 강력 추천] {text}")
        elif exam_mode and cycles <= 4:
          st.warning(f"⚠️ [수면 부족 주의] {text}")
        else:
          st.success(text)

  # 3. 낮잠 시간 계산
  elif choice.startswith("3."):
    now_time = datetime.now().time()
    default_nap = time(now_time.hour, now_time.minute)

    nap_start = st.time_input("낮잠을 시작할 시간을 입력하세요:", value=default_nap)
    nap_fall_asleep = st.slider(
        "낮잠 들 때까지 걸리는 예상 시간 (분):",
        min_value=0,
        max_value=20,
        value=5,
    )

    if st.button("알람 맞출 시간 계산하기"):
      start_dt = datetime.combine(datetime.today(), nap_start)
      st.subheader(
          f"[{nap_start.strftime('%H:%M')} 낮잠 시작 기준] 깔끔하게 깨는 알람 시간"
      )
      st.caption(
          f"※ 낮잠 드는 시간 {nap_fall_asleep}분을 반영한 결과입니다."
      )

      nap_options = [
          (
              20,
              "파워 낮잠 (20분)",
              "가장 깔끔함! 깊은 잠에 들기 전에 깨서 피로가 풀리고 머리가 맑아집니다.",
          ),
          (
              30,
              "짧은 회복 낮잠 (30분)",
              "집중력을 회복하기 좋지만, 깬 직후 5~10분 정도 약간 멍할 수 있습니다.",
          ),
          (
              90,
              "풀 사이클 낮잠 (90분)",
              "수면 1주기를 완전히 돌아서 매우
