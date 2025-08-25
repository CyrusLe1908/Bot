import discord
from discord.ext import commands
import datetime
import json
import os

# Thay thế 'YOUR_BOT_TOKEN' bằng token của bot bạn
TOKEN = os.environ['TOKEN']

# Cấu hình intents
intents = discord.Intents.default()
intents.message_content = True
intents.members = True 

# Tạo bot với tiền tố lệnh là '!' và intents đã cấu hình
bot = commands.Bot(command_prefix='!', intents=intents)

# Tên file để lưu dữ liệu thống kê
DATA_FILE = 'thong_ke.json'

# --- Hàm hỗ trợ để lưu và tải dữ liệu ---
def load_data():
    """Tải dữ liệu từ file JSON."""
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {}

def save_data(data):
    """Lưu dữ liệu vào file JSON."""
    with open(DATA_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=4)

# --- Sự kiện khi bot đã sẵn sàng ---
@bot.event
async def on_ready():
    print(f'{bot.user.name} đã sẵn sàng và đang hoạt động!')

# --- Lệnh Online ---
@bot.command(name='online')
async def go_online(ctx):
    """Ghi nhận người dùng đã online."""
    user_id = str(ctx.author.id)
    user_name = ctx.author.display_name
    current_time = datetime.datetime.now()
    
    data = load_data()
    
    # Khởi tạo dữ liệu người dùng nếu chưa tồn tại
    if user_id not in data:
        data[user_id] = {'name': user_name, 'sessions': [], 'current_session_start': None}
    
    # Kiểm tra nếu người dùng đã online
    if data[user_id].get('current_session_start'):
        await ctx.send(f'⚠️ **{user_name}** bạn đã online rồi. Vui lòng gõ `!offline` trước khi online lại.')
        return

    # Ghi lại thời gian bắt đầu phiên làm việc
    data[user_id]['current_session_start'] = current_time.isoformat()
    data[user_id]['name'] = user_name # Cập nhật tên nếu người dùng thay đổi
    save_data(data)
    
    await ctx.send(f'✅ **{user_name}** đã chấm công online vào lúc **{current_time.strftime("%H:%M:%S, %d/%m/%Y")}**.')

# --- Lệnh Offline ---
@bot.command(name='offline')
async def go_offline(ctx):
    """Ghi nhận người dùng đã offline."""
    user_id = str(ctx.author.id)
    user_name = ctx.author.display_name
    current_time = datetime.datetime.now()
    
    data = load_data()

    # Khởi tạo dữ liệu người dùng nếu chưa tồn tại
    if user_id not in data:
        data[user_id] = {'name': user_name, 'sessions': [], 'current_session_start': None}

    # Kiểm tra nếu người dùng chưa online
    if not data[user_id].get('current_session_start'):
        await ctx.send(f'⚠️ **{user_name}** bạn chưa online. Vui lòng gõ `!online` để bắt đầu.')
        return

    # Lấy thời gian bắt đầu phiên làm việc
    start_time_str = data[user_id]['current_session_start']
    start_time = datetime.datetime.fromisoformat(start_time_str)
    
    # Tính thời gian làm việc
    duration = current_time - start_time
    duration_minutes = duration.total_seconds() / 60
    
    # Lưu phiên làm việc vào danh sách sessions
    data[user_id]['sessions'].append({
        'start': start_time_str,
        'end': current_time.isoformat(),
        'duration_minutes': duration_minutes
    })
    
    # Đặt lại trạng thái phiên làm việc hiện tại
    data[user_id]['current_session_start'] = None
    data[user_id]['name'] = user_name
    save_data(data)
    
    hours = int(duration_minutes // 60)
    minutes = int(duration_minutes % 60)
    
    await ctx.send(f'❌ **{user_name}** đã chấm công offline vào lúc **{current_time.strftime("%H:%M:%S, %d/%m/%Y")}**.\nThời gian làm việc: **{hours} giờ {minutes} phút**.')

# --- Lệnh Thống kê (chỉ dành cho quản lý) ---
@bot.command(name='thongke')
@commands.has_permissions(administrator=True)
async def thong_ke(ctx, target_month: int = None, target_year: int = None):
    """Hiển thị thống kê thời gian làm việc của các thành viên.
       Sử dụng: !thongke [tháng] [năm] (Ví dụ: !thongke 8 2025)
    """
    data = load_data()
    
    if not data:
        await ctx.send("Hiện tại chưa có dữ liệu thống kê nào.")
        return

    # Xác định tháng và năm cần thống kê
    now = datetime.datetime.now()
    if target_month is None:
        target_month = now.month
    if target_year is None:
        target_year = now.year

    # Tạo embed để hiển thị kết quả
    embed = discord.Embed(
        title=f"📊 Bảng Thống Kê Tháng {target_month}/{target_year}",
        color=discord.Color.blue()
    )

    # Lặp qua từng người dùng
    for user_id, user_info in data.items():
        # Kiểm tra nếu người dùng chưa có 'sessions' thì bỏ qua
        if 'sessions' not in user_info:
            continue
            
        total_minutes = 0
        active_days = set()

        # Lặp qua từng phiên làm việc của người dùng
        for session in user_info['sessions']:
            start_time = datetime.datetime.fromisoformat(session['start'])
            
            # Chỉ tính những phiên làm việc trong tháng và năm đã chọn
            if start_time.month == target_month and start_time.year == target_year:
                total_minutes += session['duration_minutes']
                active_days.add(start_time.date())
        
        if total_minutes > 0:
            total_hours = total_minutes // 60
            remaining_minutes = int(total_minutes % 60)
            
            total_days = len(active_days)
            
            # Tạo chuỗi thông tin để hiển thị
            stats_text = (
                f"Tổng thời gian: **{int(total_hours)} giờ {remaining_minutes} phút**\n"
                f"Số ngày hoạt động: **{total_days} ngày**"
            )
            
            # Thêm trường vào embed
            embed.add_field(name=f"👤 {user_info['name']}", value=stats_text, inline=False)
            
    if not embed.fields:
        await ctx.send(f"Không có dữ liệu thống kê cho tháng {target_month}/{target_year}.")
        return

    await ctx.send(embed=embed)

# Xử lý lỗi khi người dùng không có quyền
@thong_ke.error
async def thong_ke_error(ctx, error):
    if isinstance(error, commands.MissingPermissions):
        await ctx.send("Bạn không có quyền để sử dụng lệnh này.")
    elif isinstance(error, commands.BadArgument):
        await ctx.send("Lệnh không hợp lệ. Vui lòng sử dụng `!thongke [tháng] [năm]`.")
        
# Chạy bot
bot.run(TOKEN)