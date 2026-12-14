import os
import requests
from bs4 import BeautifulSoup

TARGET_URL = "https://testcisia.it/calendario.php?tolc=cents&l=gb&lingua=inglese"
NTFY_TOPIC = os.getenv("NTFY_TOPIC", "cisianotif")


def send_notification(details: str) -> None:
  response = requests.post(
      f"https://ntfy.sh{NTFY_TOPIC}",
      data=f"BOOK NOW: {details}".encode("utf-8"),
      headers={
          "Title": "CEnT-S@HOME SEAT OPEN!",
          "Priority": "urgent",
          "Tags": "rotating_light,mortar_board",
          "Click": "https://testcisia.it",
      },
      timeout=10,
  )
  response.raise_for_status()
  print(f"ALERT SENT: {details}")


def check_cisia_seats() -> None:
  if os.getenv("TEST_MODE") == "true":
    send_notification("TEST: Sapienza Roma (ROMA) on 12/01/2027 - Seats: 5")
    return

  headers = {
      "User-Agent": (
          "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
          " (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
      )
  }
  response = requests.get(TARGET_URL, headers=headers, timeout=20)
  response.raise_for_status()
  soup = BeautifulSoup(response.text, "html.parser")

  open_slots = []

  for tr in soup.find_all("tr"):
    cells = [td.get_text(" ", strip=True) for td in tr.find_all("td")]
    if len(cells) < 8:
      continue

    test_format, university, _, city, _, seats, state, date = cells[:8]

    if "CENT@HOME" not in test_format.upper():
      continue

    has_seats = seats.isdigit() and int(seats) > 0
    is_open = "AVAILABLE" in state.upper() and "NOT" not in state.upper()

    if has_seats or is_open:
      open_slots.append(
          f"{university} ({city}) on {date} - Seats: {seats} [{state}]"
      )

  if open_slots:
    summary = "\n".join(open_slots)
    send_notification(summary)
  else:
    print("No available CENT@HOME seats.")


if __name__ == "__main__":
  check_cisia_seats()
