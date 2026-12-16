from datetime import datetime, timedelta


def format_duration(minutes):
  hours = minutes // 60
  mins = minutes % 60
  if mins == 0:
    return f"{hours}시간"
  return f"{hours}시간 {mins}분"


def get_valid_choice():
  while True:
    choice = input("\n원하는 메뉴 번호를 입력하세요 (1 또는 2): ").strip()
    if choice in ("1", "2"):
      return choice
    print("[오류] 1 또는 2 중에서 다시 입력해 주세요.")


def get_valid_time(prompt_message):
  while True:
    time_input = input(prompt_message).strip()
    try:
      parsed_time = datetime.strptime(time_input, "%H:%M")
      return time_input, parsed_time
    except ValueError:
      print("[오류] 시간 형식이 올바르지 않습니다. '23:30'처럼 HH:MM 형식으로 다시 입력해 주세요.")


def ask_restart():
  while True:
    answer = input("\n다시 계산하시겠습니까? (y/n): ").strip().lower()
    if answer in ("y", "yes"):
      return True
    elif answer in ("n", "no"):
      return False
    print("[오류] 'y' 또는 'n'으로 입력해 주세요.")


def calculate_sleep_times():
  cycle_minutes = 90
  fall_asleep_minutes = 15

  print("=== 렘수면(수면 주기) 계산기 ===")
  print(
      f"※ 안내: 모든 계산에는 누워서 잠드는 데 걸리는 평균 시간({fall_asleep_minutes}분)이"
      " 자동으로 반영됩니다."
  )

  while True:
    print("\n" + "-" * 45)
    print("1. 취침 시간 입력 → 일어나야 하는 시간 계산")
    print("2. 일어나야 하는 시간 입력 → 취침 시간 계산")

    choice = get_valid_choice()

    if choice == "1":
      bed_input, bed_time = get_valid_time("\n취침 시간을 입력하세요 (예: 23:30): ")
      print(
          f"\n[{bed_input} 취침 기준] 잠드는 시간 {fall_asleep_minutes}분을 반영한 일어나야 하는"
          " 시간입니다:"
      )

      for cycles in range(3, 7):
        actual_sleep_minutes = cycle_minutes * cycles
        total_minutes = fall_asleep_minutes + actual_sleep_minutes
        wake_time = bed_time + timedelta(minutes=total_minutes)
        print(
            f"- {wake_time.strftime('%H:%M')}에 일어나기 → 실제 수면 시간:"
            f" {format_duration(actual_sleep_minutes)} ({cycles}주기)"
        )

    elif choice == "2":
      wake_input, wake_time = get_valid_time("\n일어나야 하는 시간을 입력하세요 (예: 07:00): ")
      print(
          f"\n[{wake_input} 기상 기준] 잠드는 시간 {fall_asleep_minutes}분을 반영한 추천 취침"
          " 시간입니다:"
      )

      for cycles in range(6, 2, -1):
        actual_sleep_minutes = cycle_minutes * cycles
        total_minutes = fall_asleep_minutes + actual_sleep_minutes
        bed_time = wake_time - timedelta(minutes=total_minutes)
        print(
            f"- {bed_time.strftime('%H:%M')}에 취침하기 → 실제 수면 시간:"
            f" {format_duration(actual_sleep_minutes)} ({cycles}주기)"
        )

    if not ask_restart():
      print("\n렘수면 계산기를 종료합니다. 안녕히 주무세요!")
      break


if __name__ == "__main__":
  calculate_sleep_times()
