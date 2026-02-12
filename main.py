import requests
import random
import asyncio
import os
from telegram import Bot
from telegram.error import TelegramError
from datetime import datetime

# Environment variables
BOT_TOKEN = os.environ.get('BOT_TOKEN')
CHANNEL_ID = os.environ.get('CHANNEL_ID')
API_URL = "https://draw.ar-lottery01.com/WinGo/WinGo_1M/GetHistoryIssuePage.json"

bot = Bot(token=BOT_TOKEN)
last_period = None

def fetch_data():
    try:
        res = requests.get(API_URL, timeout=10)
        return res.json()['data']['list']
    except Exception as e:
        print(f"API Error: {e}")
        return []

def get_prediction():
    data = fetch_data()
    if not data:
        return "BIG", [0,1], "123456", "123455"
    
    latest = data[0]
    current = latest['issueNumber']
    next_period = str(int(current) + 1)
    
    last_5 = []
    for item in data[:5]:
        num = int(item['number'])
        last_5.append("BIG" if num >= 5 else "SMALL")
    
    big_count = last_5.count("BIG")
    pred = "SMALL" if big_count > 2 else "BIG"
    
    if pred == "BIG":
        opp = random.sample([0,1,2,3,4], 2)
    else:
        opp = random.sample([5,6,7,8,9], 2)
    
    return pred, sorted(opp), next_period, current

def check_win_loss(period, prediction, opposite_nums):
    data = fetch_data()
    for item in data:
        if item['issueNumber'] == period:
            num = int(item['number'])
            size = "BIG" if num >= 5 else "SMALL"
            if prediction == size or num in opposite_nums:
                return num, size, "WIN 🎯"
            else:
                return num, size, "LOSS 💔"
    return None, None, None

async def auto_predict():
    global last_period
    print("🤖 Bot Started... Railway par 24x7 chal raha hai!")
    print(f"📢 Channel: {CHANNEL_ID}")
    
    while True:
        try:
            pred, opp, next_per, current = get_prediction()
            
            if last_period != current:
                # Send prediction
                msg = f"""
━━━━━━━━━━━━━━━━━━━━━
🎯 PREDICTION
━━━━━━━━━━━━━━━━━━━━━
📊 PERIOD: {next_per}
📌 SIZE: {pred}
🎲 NUMS: {opp[0]} & {opp[1]}
⏰ TIME: {datetime.now().strftime('%H:%M:%S')}
━━━━━━━━━━━━━━━━━━━━━"""
                await bot.send_message(CHANNEL_ID, msg)
                print(f"✅ Prediction sent for period {next_per}")
                last_period = current
                
                # Wait 60 seconds for result
                await asyncio.sleep(60)
                
                # Check result
                num, size, result = check_win_loss(next_per, pred, opp)
                if num:
                    res_msg = f"""
━━━━━━━━━━━━━━━━━━━━━
📊 RESULT
━━━━━━━━━━━━━━━━━━━━━
📌 PERIOD: {next_per}
🎲 NUMBER: {num} ({size})
📌 PRED: {pred}
🎯 OPP NUMS: {opp[0]} & {opp[1]}
━━━━━━━━━━━━━━━━━━━━━
{result}
━━━━━━━━━━━━━━━━━━━━━"""
                    await bot.send_message(CHANNEL_ID, res_msg)
                    print(f"✅ Result sent for period {next_per} - {result}")
            
            await asyncio.sleep(5)
            
        except TelegramError as e:
            print(f"❌ Telegram Error: {e}")
            await asyncio.sleep(10)
        except Exception as e:
            print(f"❌ Error: {e}")
            await asyncio.sleep(10)

async def main():
    print("🚀 Starting prediction bot...")
    if not BOT_TOKEN or not CHANNEL_ID:
        print("❌ Error: BOT_TOKEN or CHANNEL_ID not set!")
        return
    await auto_predict()

if __name__ == "__main__":
    asyncio.run(main())
