from datetime import datetime, timedelta


def format_duration(minutes):
  hours = minutes // 60
  mins = minutes % 60
  if mins == 0:
    return f"{hours}시간"
  return f"{hours}시간 {mins}분"


def calculate_sleep_times():
  cycle_minutes = 90
  fall_asleep_minutes = 15

  print("=== 렘수면(수면 주기) 계산기 ===")
  print(
      f"※ 안내: 모든 계산에는 누워서 잠드는 데 걸리는 평균 시간({fall_asleep_minutes}분)이"
      " 자동으로 반영됩니다.\n"
  )

  print("1. 잠드는 시간 입력 → 추천 기상 시간 계산")
  print("2. 일어나야 하는 시간 입력 → 추천 취침 시간 계산")

  choice = input("\n원하는 메뉴 번호를 입력하세요 (1 또는 2): ").strip()

  if choice == "1":
    bed_input = input("\n잠자리에 드는 시간을 입력하세요 (예: 23:30): ").strip()
    try:
      bed_time = datetime.strptime(bed_input, "%H:%M")
      print(
          f"\n[{bed_input} 취침 기준] 잠드는 시간 {fall_asleep_minutes}분을 더한 추천 기상"
          " 시간입니다:"
      )

      # 3주기(4시간 30분) ~ 6주기(9시간) 계산
      for cycles in range(3, 7):
        actual_sleep_minutes = cycle_minutes * cycles
        total_minutes = fall_asleep_minutes + actual_sleep_minutes
        wake_time = bed_time + timedelta(minutes=total_minutes)
        print(
            f"- {wake_time.strftime('%H:%M')} 기상 → 실제 수면 시간:"
            f" {format_duration(actual_sleep_minutes)} ({cycles}주기)"
        )
    except ValueError:
      print("\n[오류] 시간 형식이 올바르지 않습니다. '23:30'처럼 HH:MM 형식으로 입력해 주세요.")

  elif choice == "2":
    wake_input = input("\n일어나야 하는 시간을 입력하세요 (예: 07:00): ").strip()
    try:
      wake_time = datetime.strptime(wake_input, "%H:%M")
      print(
          f"\n[{wake_input} 기상 기준] 잠드는 시간 {fall_asleep_minutes}분을 고려한 추천 취침"
          " 시간입니다:"
      )

      # 6주기(9시간) ~ 3주기(4시간 30분) 순서로 출력
      for cycles in range(6, 2, -1):
        actual_sleep_minutes = cycle_minutes * cycles
        total_minutes = fall_asleep_minutes + actual_sleep_minutes
        bed_time = wake_time - timedelta(minutes=total_minutes)
        print(
            f"- {bed_time.strftime('%H:%M')} 취침 → 실제 수면 시간:"
            f" {format_duration(actual_sleep_minutes)} ({cycles}주기)"
        )
    except ValueError:
      print("\n[오류] 시간 형식이 올바르지 않습니다. '07:00'처럼 HH:MM 형식으로 입력해 주세요.")

  else:
    print("\n[오류] 1 또는 2 중에서 선택해 주세요.")


if __name__ == "__main__":
  calculate_sleep_times()
