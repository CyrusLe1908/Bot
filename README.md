# Discord Attendance Bot (Chấm công)

## Tính năng
- /checkin [note]
- /checkout [note]
- /status — tổng giờ hôm nay, đang làm hay nghỉ
- /report [dd/mm/yyyy] — BXH ngày
- /leaderboard <start dd/mm/yyyy> <end dd/mm/yyyy> — BXH khoảng ngày
- /export <start> <end> — xuất CSV (cần quyền Manage Server)

> Múi giờ mặc định: Asia/Ho_Chi_Minh (có thể đổi qua env `TZ`).

## Cấu hình môi trường
- `DISCORD_TOKEN` — token bot
- `TZ` — ví dụ `Asia/Ho_Chi_Minh` (tuỳ chọn)
- `DB_PATH` — đường dẫn DB SQLite (tuỳ chọn, mặc định `attendance.db`)
- `PREFIX` — prefix lệnh (không cần nếu chỉ dùng slash)

## Chạy local
```bash
python -m venv .venv && source .venv/bin/activate  # Windows dùng .venv\Scripts\activate
pip install -r requirements.txt
export DISCORD_TOKEN=your_token_here
python bot.py
