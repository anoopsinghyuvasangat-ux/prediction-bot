import requests
import random
import asyncio
from telegram import Bot

BOT_TOKEN = "8229598243:AAE6LA3Ej_n3Qdwl-ibvy40Wt5hKHtcYOws"
CHANNEL_ID = "@RAJAGAMEVIPPREDICTION9"
API_URL = "https://draw.ar-lottery01.com/WinGo/WinGo_1M/GetHistoryIssuePage.json"

bot = Bot(token=BOT_TOKEN)
last_period = None

def fetch_data():
    try:
        res = requests.get(API_URL, timeout=10)
        return res.json()['data']['list']
    except:
        return []

def get_prediction():
    data = fetch_data()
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
    while True:
        try:
            pred, opp, next_per, current = get_prediction()
            
            if last_period != current:
                msg = f"""
━━━━━━━━━━━━━━━━━━━━━
🎯 PREDICTION
━━━━━━━━━━━━━━━━━━━━━
📊 PERIOD: {next_per}
📌 SIZE: {pred}
🎲 NUMS: {opp[0]} & {opp[1]}
━━━━━━━━━━━━━━━━━━━━━"""
                await bot.send_message(CHANNEL_ID, msg)
                last_period = current
                
                await asyncio.sleep(60)
                num, size, result = check_win_loss(next_per, pred, opp)
                
                if num:
                    res_msg = f"""
━━━━━━━━━━━━━━━━━━━━━
📊 RESULT
━━━━━━━━━━━━━━━━━━━━━
📌 PERIOD: {next_per}
🎲 NUMBER: {num} ({size})
📌 PRED: {pred}
━━━━━━━━━━━━━━━━━━━━━
{result}
━━━━━━━━━━━━━━━━━━━━━"""
                    await bot.send_message(CHANNEL_ID, res_msg)
            
            await asyncio.sleep(5)
        except:
            await asyncio.sleep(5)

async def main():
    print("🤖 Bot Started...")
    await auto_predict()

if __name__ == "__main__":
    asyncio.run(main())
