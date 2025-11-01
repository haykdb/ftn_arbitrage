# Quick Start Guide - FTN Arbitrage Bot

## 5-Minute Setup

### Step 1: Install Poetry & Dependencies

**Install Poetry (if not already installed):**
```bash
curl -sSL https://install.python-poetry.org | python3 -
```

**Install project dependencies:**
```bash
poetry install
```

### Step 2: Get Your API Keys

**Gate.io:**
1. Log in to Gate.io
2. Go to Profile → API Management
3. Create new API key
4. ⚠️ Enable **Spot Trading** only
5. ❌ Disable **Withdrawals**
6. Save your API key and Secret

**MEXC:**
1. Log in to MEXC
2. Go to Account → API Management
3. Create new API key
4. ⚠️ Enable **Spot Trading** only
5. ❌ Disable **Withdrawals**
6. Save your API key and Secret

### Step 3: Configure the Bot

**Option 1: Environment Variables (Recommended)**

Create a `.env` file:
```bash
GATEIO_API_KEY=your_gate_api_key
GATEIO_SECRET=your_gate_secret
MEXC_API_KEY=your_mexc_api_key
MEXC_SECRET=your_mexc_secret
```

**Option 2: Direct Configuration**

Edit `ftn_arbitrage_bot.py`, find the `Config` class and update:
```python
GATEIO_API_KEY: str = "your_actual_key"
GATEIO_SECRET: str = "your_actual_secret"
MEXC_API_KEY: str = "your_actual_key"
MEXC_SECRET: str = "your_actual_secret"
```

### Step 4: Test Your Connection

```bash
poetry run python test_connection.py
```

This will verify:
- ✅ API keys work
- ✅ Trading permissions enabled
- ✅ FTN/USDT markets accessible
- ✅ Current balances

### Step 5: Run the Bot (Test Mode)

```bash
poetry run python ftn_arbitrage_bot.py

# Or activate Poetry shell and run directly
poetry shell
python ftn_arbitrage_bot.py
```

The bot starts in **DRY RUN** mode by default - it will find opportunities but won't execute trades.

Watch the console output:
```
🚀 Starting FTN/USDT Arbitrage Bot
📊 Trading pair: FTN/USDT
💰 Trade amount: 100 USDT
📈 Min profit: 0.5%
🔧 Mode: DRY RUN

🔍 No arbitrage opportunity (iteration 10)
💼 Balances:
   GATEIO: 300.00 USDT, 150.0000 FTN
   MEXC: 300.00 USDT, 150.0000 FTN
```

### Step 6: Go Live (When Ready)

1. Edit `ftn_arbitrage_bot.py`
2. Find the Config class
3. Change: `DRY_RUN: bool = True` → `DRY_RUN: bool = False`
4. Start the bot: `poetry run python ftn_arbitrage_bot.py`

## 🎯 What to Expect

### Normal Operation
- Bot checks prices every 5 seconds
- Most of the time: **No opportunities** (markets are efficient)
- When found: Executes trades automatically
- Logs everything to `arbitrage_bot.log`

### Typical Profit Margins
- **0.3-1.5%** per trade (after fees)
- **Few opportunities** per day (varies with volatility)
- Best during high volatility periods

### When to Rebalance
You'll get a Telegram alert when:
- USDT < 50 on either exchange
- FTN < 25 on either exchange

Then manually transfer funds to balance both exchanges.

## ⚙️ Key Settings to Adjust

```python
# In Config class:

MIN_PROFIT_PERCENTAGE: float = 0.5  # Lower = more opportunities, less profit
TRADE_AMOUNT_USDT: float = 100      # Start small, increase gradually
SCAN_INTERVAL_SECONDS: float = 5.0  # Lower = faster scanning, more API calls
```

## 📱 Setting Up Telegram (Optional)

1. Open Telegram and search for `@BotFather`
2. Send: `/newbot`
3. Follow prompts, get your `BOT_TOKEN`
4. Message your new bot
5. Visit: `https://api.telegram.org/bot<BOT_TOKEN>/getUpdates`
6. Find your `chat_id` in the JSON response
7. Add both to `.env` or Config class

## 🔍 Monitoring

**View Logs:**
```bash
tail -f arbitrage_bot.log
```

**Check Status:**
- Watch console output
- Check Telegram messages
- Review log file periodically

## 🛑 Stopping the Bot

Press `Ctrl + C` in the terminal

The bot will:
- Stop gracefully
- Send shutdown notification to Telegram
- Save final log entries

## ⚠️ Important Reminders

1. **Start in DRY RUN mode** - test for at least 24 hours
2. **Begin with small amounts** - $50-100 per trade
3. **Monitor closely** - especially first week
4. **Keep reserves** - don't use entire portfolio
5. **Rebalance promptly** - when alerted
6. **Check logs daily** - look for errors or issues

## 🆘 Common Issues

**Bot doesn't find opportunities:**
- Normal! Markets are often efficient
- Try lowering `MIN_PROFIT_PERCENTAGE` to 0.3%
- Check during high volatility times

**API errors:**
- Verify API keys and permissions
- Check rate limits (bot has rate limiting built-in)
- Ensure exchanges are online

**Balance alerts:**
- Transfer funds manually between exchanges
- Takes 10-30 minutes typically
- Factor in network fees

## 📞 Need Help?

1. Check `arbitrage_bot.log`
2. Review README.md
3. Run `test_connection.py`
4. Verify exchange status pages

---

**You're all set! Start the bot and watch for opportunities. 🚀**

Remember: Crypto trading carries risk. Start small and scale gradually!
