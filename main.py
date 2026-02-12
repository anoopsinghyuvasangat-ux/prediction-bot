import random
import asyncio
import os
from telegram import Bot
from telegram.error import TelegramError
from datetime import datetime

# Environment variables
BOT_TOKEN = os.environ.get('BOT_TOKEN')
CHANNEL_ID = os.environ.get('CHANNEL_ID')

bot = Bot(token=BOT_TOKEN)

# ============ PRO LEVEL VARIABLES ============
history = []  # पिछले 10 रिजल्ट
current_streak = 0
last_result = None
total_predictions = 0
wins = 0
losses = 0

# ============ PERIOD GENERATOR ============
def generate_period():
    """20260212100010282 जैसा PERIOD बनाओ"""
    now = datetime.now()
    date = now.strftime('%Y%m%d')  # 20260212
    base = f"{date}100010"  # फिक्स फॉर्मेट
    random_digits = ''.join([str(random.randint(0,9)) for _ in range(4)])
    return f"{base}{random_digits}"

# ============ PRO PREDICTION LOGIC ============
def get_prediction():
    global history, current_streak, last_result
    
    # 📊 PATTERN ANALYSIS
    if len(history) >= 3:
        last_3 = history[-3:]
        
        # अगर 2 LOSS लगातार
        if last_3.count("LOSS") >= 2:
            pred = "BIG" if history[-1] == "SMALL" else "SMALL"
            confidence = "HIGH 🔥"
            
        # अगर 2 WIN लगातार  
        elif last_3.count("WIN") >= 2:
            pred = "SMALL" if history[-1] == "BIG" else "BIG"
            confidence = "MEDIUM ⚡"
            
        # अगर ALTERNATE हो रहा है
        elif history[-1] != history[-2]:
            pred = history[-1]  # वही चलने दो
            confidence = "LOW 🌟"
            
        else:
            pred = random.choice(["BIG", "SMALL"])
            confidence = "RANDOM 🎲"
    else:
        pred = random.choice(["BIG", "SMALL"])
        confidence = "START 🚀"
    
    # OPPOSITE NUMBERS
    if pred == "BIG":
        opp = sorted(random.sample([0,1,2,3,4], 2))
    else:
        opp = sorted(random.sample([5,6,7,8,9], 2))
    
    return pred, opp, confidence

# ============ RESULT GENERATOR ============
def generate_result(prediction):
    global history, current_streak, last_result, total_predictions, wins, losses
    
    # 🎯 REALISTIC WIN RATE (45%)
    if len(history) >= 3:
        last_3 = history[-3:]
        loss_count = last_3.count("LOSS")
        
        # लगातार 3 LOSS के बाद PAKKA WIN
        if loss_count >= 3:
            is_win = True
        # लगातार 2 WIN के बाद LOSS का चांस  
        elif history[-2:].count("WIN") == 2:
            is_win = random.random() < 0.3
        else:
            is_win = random.random() < 0.45
    else:
        is_win = random.random() < 0.45
    
    if is_win:
        # WIN
        if random.random() < 0.7:
            number = random.choice([0,1,2,3,4] if prediction == "SMALL" else [5,6,7,8,9])
        else:
            number = random.choice([0,1,2,3,4] if prediction == "BIG" else [5,6,7,8,9])
        
        size = "SMALL" if number < 5 else "BIG"
        result = "WIN ✅"
        wins += 1
        current_streak = current_streak + 1 if current_streak > 0 else 1
        last_result = "WIN"
    else:
        # LOSS
        if prediction == "BIG":
            number = random.choice([0,1,2,3,4])
        else:
            number = random.choice([5,6,7,8,9])
        size = "SMALL" if number < 5 else "BIG"
        result = "LOSS ❌"
        losses += 1
        current_streak = current_streak - 1 if current_streak < 0 else -1
        last_result = "LOSS"
    
    total_predictions += 1
    history.append(result)
    if len(history) > 10:
        history.pop(0)
    
    return number, size, result

# ============ AUTO PREDICTION ============
async def auto_predict():
    print("🤖 BDG STYLE PRO BOT STARTED...")
    print(f"📢 CHANNEL: {CHANNEL_ID}")
    print("🎯 PATTERN BASE PREDICTION 24x7")
    
    while True:
        try:
            # 1. GENERATE PERIOD
            period = generate_period()
            
            # 2. GET PREDICTION
            prediction, opposite_nums, confidence = get_prediction()
            
            # 3. SEND PREDICTION
            pred_msg = f"""
━━━━━━━━━━━━━━━━━━━━━
🎯 BDG PRO PREDICTION 🎯
━━━━━━━━━━━━━━━━━━━━━

🆔 PERIOD: {period}
⏰ TIME: {datetime.now().strftime('%I:%M:%S %p')}
📊 CONFIDENCE: {confidence}

━━━━━━━━━━━━━━━━━━━━━
📌 SIZE: {prediction}
🎲 OPPOSITE: {opposite_nums[0]} & {opposite_nums[1]}

📈 LIVE STATS:
├─ ✅ WIN: {wins}
├─ ❌ LOSS: {losses}
├─ 🔥 STREAK: {current_streak}
└─ ⚡ ACCURACY: {round(wins/(total_predictions or 1)*100, 1)}%

━━━━━━━━━━━━━━━━━━━━━
⏳ RESULT IN 1 MINUTE...
━━━━━━━━━━━━━━━━━━━━━"""
            
            await bot.send_message(CHANNEL_ID, pred_msg)
            print(f"✅ Prediction sent - Period: {period}")
            
            # 4. WAIT 60 SECONDS
            await asyncio.sleep(60)
            
            # 5. GENERATE AND SEND RESULT
            number, size, result = generate_result(prediction)
            
            result_msg = f"""
━━━━━━━━━━━━━━━━━━━━━
📊 GAME RESULT 📊
━━━━━━━━━━━━━━━━━━━━━

🆔 PERIOD: {period}
⏰ TIME: {datetime.now().strftime('%I:%M:%S %p')}

━━━━━━━━━━━━━━━━━━━━━
🎲 NUMBER: {number} ({size})
📌 PREDICTION: {prediction}
🎯 OPPOSITE: {opposite_nums[0]} & {opposite_nums[1]}

━━━━━━━━━━━━━━━━━━━━━
{result}

📊 HISTORY:
{get_history_display()}

🎯 NEXT PREDICTION IN 30 SEC...
━━━━━━━━━━━━━━━━━━━━━"""
            
            await bot.send_message(CHANNEL_ID, result_msg)
            print(f"✅ Result sent - {result}")
            
            # 6. WAIT 30 SECONDS
            await asyncio.sleep(30)
            
        except Exception as e:
            print(f"❌ Error: {e}")
            await asyncio.sleep(10)

def get_history_display():
    """पिछले 5 रिजल्ट दिखाओ"""
    if len(history) < 5:
        return "🔴 COLLECTING DATA..."
    
    recent = history[-5:]
    display = []
    for r in recent:
        if r == "WIN ✅":
            display.append("🟢")
        else:
            display.append("🔴")
    
    return f"{' '.join(display)} ({len(recent)} games)"

async def main():
    if not BOT_TOKEN or not CHANNEL_ID:
        print("❌ ERROR: BOT_TOKEN or CHANNEL_ID not set!")
        return
    await auto_predict()

if __name__ == "__main__":
    asyncio.run(main())
