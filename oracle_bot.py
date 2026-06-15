import logging
import yfinance as yf
import pandas_ta as ta
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes, ConversationHandler

logging.basicConfig(level=logging.INFO)

# ===================== CONFIG =====================
MASTER_PASSKEY = "NAS.IO v2"
# ================================================

PASSWORD = range(1)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🔮 **NAS.IO Oracle v2.0** - Legendary Market AI\n\n"
        "Passkey: `NAS.IO v2`\n\n"
        "Commands:\n"
        "/login — Access Oracle\n"
        "/analyze <ticker> — Get signals\n"
        "/signals — Strategy info\n"
        "/help — Help\n\n"
        "Best for: GC=F (Gold/XAUUSD), EURUSD=X, AAPL, etc.\n"
        "⚠️ Not financial advice."
    )

async def login_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("🔑 Enter passkey:")
    return PASSWORD

async def login_password(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message.text.strip() == MASTER_PASSKEY:
        context.user_data['authenticated'] = True
        await update.message.reply_text("✅ Oracle Access Granted! Use /analyze GC=F")
    else:
        await update.message.reply_text("❌ Wrong passkey. Try again.")
    return ConversationHandler.END

def get_market_analysis(ticker_symbol: str) -> str:
    try:
        ticker_symbol = ticker_symbol.upper().strip()
        hist = yf.download(ticker_symbol, period="1mo", interval="1d", progress=False)
        if hist.empty:
            return "❌ No data. Try: `GC=F` (Gold), `EURUSD=X`, `AAPL`"

        # Technical Indicators
        hist['SMA20'] = ta.sma(hist['Close'], length=20)
        hist['SMA50'] = ta.sma(hist['Close'], length=50)
        hist['RSI'] = ta.rsi(hist['Close'], length=14)
        macd = ta.macd(hist['Close'])
        hist['MACD'] = macd['MACD_12_26_9']
        bb = ta.bbands(hist['Close'], length=20)
        hist['BB_upper'] = bb['BBU_20_2.0']
        hist['BB_lower'] = bb['BBL_20_2.0']

        latest = hist.iloc[-1]
        prev = hist.iloc[-2] if len(hist) > 1 else latest

        # Advanced Signal Logic
        ma_bull = latest['SMA20'] > latest['SMA50'] and prev['SMA20'] <= prev['SMA50']
        ma_bear = latest['SMA20'] < latest['SMA50'] and prev['SMA20'] >= prev['SMA50']
        rsi_oversold = latest.get('RSI', 50) < 35
        rsi_overbought = latest.get('RSI', 50) > 65
        macd_bull = latest['MACD'] > 0 and (prev['MACD'] <= 0 if not pd.isna(prev['MACD']) else False)

        signal = "HOLD"
        strength = "Weak"
        po_action = "Wait"
        expiry = "5-15 min"

        if ma_bull and rsi_oversold and macd_bull:
            signal = "🟢 **STRONG BUY**"
            strength = "Strong"
            po_action = "🔼 OPEN UP"
        elif ma_bear and rsi_overbought:
            signal = "🔴 **STRONG SELL**"
            strength = "Strong"
            po_action = "🔽 OPEN DOWN"
        elif ma_bull or rsi_oversold:
            signal = "🟢 BUY"
            strength = "Medium"
            po_action = "🔼 OPEN UP"
        elif ma_bear or rsi_overbought:
            signal = "🔴 SELL"
            strength = "Medium"
            po_action = "🔽 OPEN DOWN"

        analysis = f"**🔮 NAS.IO Oracle v2.0**\n"
        analysis += f"**Asset**: {ticker_symbol}\n"
        analysis += f"**Price**: {latest['Close']:.4f}\n"
        analysis += f"**Signal**: {signal} ({strength})\n"
        analysis += f"**RSI**: {latest.get('RSI', 50):.1f}\n"
        analysis += f"**Pocket Option**: **{po_action}** | Expiry: {expiry}\n\n"

        if "GC=F" in ticker_symbol or "XAU" in ticker_symbol:
            analysis += "💡 **Gold Tip**: Strong signals work best during London/NY session.\n"

        analysis += "⚠️ Not financial advice. Always manage risk."
        return analysis

    except Exception as e:
        return f"❌ Error analyzing {ticker_symbol}\nTry GC=F for Gold."

async def analyze(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.user_data.get('authenticated'):
        await update.message.reply_text("🔒 Please /login first with passkey.")
        return
    if not context.args:
        await update.message.reply_text("Usage: /analyze GC=F")
        return
    result = get_market_analysis(" ".join(context.args))
    await update.message.reply_text(result, parse_mode='Markdown')

async def signals(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.user_data.get('authenticated'):
        await update.message.reply_text("🔒 Please /login first.")
        return
    await update.message.reply_text(
        "📈 **NAS.IO Oracle Strategies**\n\n"
        "• Strong signals = High probability\n"
        "• Pocket Option: Use 5-10 min expiry\n"
        "• Best on Gold (GC=F) & Major Forex\n"
        "• Always use stop-loss & risk management"
    )

async def help_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Send /analyze <ticker>\nExample: /analyze GC=F")

def main():
    TOKEN = "YOUR_BOT_TOKEN_HERE"   # ← Replace with your real token
    app = Application.builder().token(TOKEN).build()
    
    login_handler = ConversationHandler(
        entry_points=[CommandHandler('login', login_start)],
        states={PASSWORD: [MessageHandler(filters.TEXT & \~filters.COMMAND, login_password)]},
        fallbacks=[],
    )
    
    app.add_handler(CommandHandler("start", start))
    app.add_handler(login_handler)
    app.add_handler(CommandHandler("analyze", analyze))
    app.add_handler(CommandHandler("signals", signals))
    app.add_handler(CommandHandler("help", help_cmd))
    
    print("🔮 NAS.IO Oracle v2.0 is running!")
    app.run_polling()

if __name__ == '__main__':
    main()