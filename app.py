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

  # 사이드바나 상단에 시험 기간 모드 옵션 추가
  exam_mode = st.toggle(
      "📝 시험 기간 모드 켜기 (충분한 수면 위주로 추천)", value=False
  )

  if exam_mode:
    st.warning(
        "💡 **시험 기간 모드 활성화!** 기억력을 오래 유지하려면 최소 **5주기(7시간 30분)** 이상"
        " 자는 것이 좋습니다."
    )

  st.divider()

  choice = st.radio(
      "원하는 메뉴를 선택하세요:",
      [
          "1. 취침 시간 입력 → 일어나야 하는 시간 계산",
          "2. 일어나야 하는 시간 입력 → 취침 시간 계산",
          "3. 낮잠 시간 계산 (깔끔하게 깨는 시간)",
          "4. 시험 기간 맞춤 수면 스케줄 (다음 날 시험 시간 기준)",
      ],
  )

  st.divider()

  # 1. 취침 시간 입력 -> 기상 시간 계산
  if choice.startswith("1."):
    selected_time = st.time_input(
        "취침 시간을 입력하세요 (예: 23:30):", value=time(23, 30)
    )

    if st.button("기상 시간 계산하기", type="primary"):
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

    if st.button("취침 시간 계산하기", type="primary"):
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
    nap_start = st.time_input(
        "낮잠을 시작할 시간을 입력하세요:",
        value=datetime.now().time().replace(second=0, microsecond=0),
    )
    nap_fall_asleep = st.slider(
        "낮잠 들 때까지 걸리는 예상 시간 (분):",
        min_value=0,
        max_value=20,
        value=5,
    )

    if st.button("알람 맞출 시간 계산하기", type="primary"):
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
              "수면 1주기를 완전히 돌아서 매우 개운하지만, 밤잠에 방해되지 않게 오후 3시 이전에 자는 것이 좋습니다.",
          ),
      ]

      for mins, title, desc in nap_options:
        wake_dt = start_dt + timedelta(minutes=nap_fall_asleep + mins)
        st.success(
            f"**{wake_dt.strftime('%H:%M')}**에 일어나기 — **{title}**\n\n{desc}"
        )

  # 4. 시험 기간 맞춤 수면 스케줄
  elif choice.startswith("4."):
    exam_start = st.time_input(
        "다음 날 첫 시험 시작 시간을 입력하세요 (예: 09:00):", value=time(9, 0)
    )
    wake_buffer_hours = st.radio(
        "뇌를 깨우는 여유 시간 선택:",
        ["시험 3시간 전 기상 (가장 이상적)", "시험 2시간 30분 전 기상 (추천)"],
    )

    if st.button("시험 최적화 수면 스케줄 보기", type="primary"):
      exam_dt = datetime.combine(datetime.today(), exam_start)
      buffer_minutes = 180 if "3시간" in wake_buffer_hours else 150
      best_wake_dt = exam_dt - timedelta(minutes=buffer_minutes)

      st.subheader(
          f"🎯 [{exam_start.strftime('%H:%M')} 시험 기준] 뇌 활성화 맞춤 스케줄"
      )
      st.info(
          "우리 뇌는 잠에서 깬 직후 **약 2~3시간**이 지나야 집중력과 사고력이 최고치에 도달합니다.\n\n"
          f"따라서 **{best_wake_dt.strftime('%H:%M')}**에 일어나는 것을 목표로 잡았습니다!"
      )

      st.markdown("#### 1️⃣ 전날 밤 추천 취침 시간")
      for cycles, label in [
          (6, "최상의 컨디션 (9시간)"),
          (5, "시험 기간 표준 추천 (7시간 30분)"),
          (4, "최소 방어선 (6시간 - 피곤할 수 있음)"),
      ]:
        actual_sleep_minutes = cycle_minutes * cycles
        total_minutes = fall_asleep_minutes + actual_sleep_minutes
        bed_dt = best_wake_dt - timedelta(minutes=total_minutes)
        if cycles >= 5:
          st.success(
              f"⭐ **{bed_dt.strftime('%H:%M')}** 취침 →"
              f" **{best_wake_dt.strftime('%H:%M')}** 기상 ({label})"
          )
        else:
          st.warning(
              f"⚠️ **{bed_dt.strftime('%H:%M')}** 취침 →"
              f" **{best_wake_dt.strftime('%H:%M')}** 기상 ({label})"
          )

      st.markdown("#### 2️⃣ 시험 당일 아침 타임라인")
      meal_dt = best_wake_dt + timedelta(minutes=30)
      review_dt = best_wake_dt + timedelta(minutes=60)
      st.write(f"- **{best_wake_dt.strftime('%H:%M')}** : 기상 후 물 한 잔 마시기 & 가볍게 스트레칭 (햇빛 쬐기)")
      st.write(f"- **{meal_dt.strftime('%H:%M')}** : 소화가 잘되는 아침 식사 (탄수화물+단백질, 과식 금지)")
      st.write(f"- **{review_dt.strftime('%H:%M')}** : 새로운 내용을 외우기보다, 틀렸던 문제나 요약본 가볍게 훑기")
      st.write(f"- **{exam_start.strftime('%H:%M')}** : 뇌 활성도 100% 상태에서 시험 시작!")


if __name__ == "__main
