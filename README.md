# FTN/USDT Arbitrage Bot

An automated cryptocurrency arbitrage bot that monitors and executes profitable trades between Gate.io and MEXC exchanges for the FTN/USDT trading pair.

## 🎯 Features

- **Real-time Price Monitoring**: Continuously scans orderbooks on both exchanges
- **VWAP-based Pricing**: Uses Volume-Weighted Average Price for accurate executable prices
- **Automatic Trade Execution**: Executes simultaneous buy/sell orders when profitable opportunities arise
- **Fee & Slippage Accounting**: Considers trading fees and slippage in profit calculations
- **Balance Monitoring**: Alerts when exchange balances get low
- **Telegram Notifications**: Real-time alerts for opportunities, trades, and balance issues
- **Dry Run Mode**: Test the bot without risking real funds
- **Configurable Parameters**: Customize profit thresholds, trade amounts, and more

## 📋 Prerequisites

- Python 3.8 or higher
- Poetry (Python dependency manager)
- Active accounts on Gate.io and MEXC exchanges
- API keys with trading permissions from both exchanges
- A Telegram bot (optional but recommended)
- Initial balance: 300 USDT + 150 FTN on each exchange

## 🚀 Quick Start

### 1. Install Poetry

If you don't have Poetry installed:

```bash
# On Linux, macOS, Windows (WSL)
curl -sSL https://install.python-poetry.org | python3 -

# Or using pip
pip install poetry
```

### 2. Clone or Download the Bot

Download all files to your local machine.

### 3. Install Dependencies

```bash
# Install all dependencies
poetry install

# Or install without dev dependencies
poetry install --without dev
```

### 3. Configure API Keys

#### Option A: Using Environment Variables (Recommended)

1. Copy the example environment file:
```bash
cp .env.example .env
```

2. Edit `.env` and add your credentials:
```bash
GATEIO_API_KEY=your_actual_gateio_api_key
GATEIO_SECRET=your_actual_gateio_secret
MEXC_API_KEY=your_actual_mexc_api_key
MEXC_SECRET=your_actual_mexc_secret
TELEGRAM_BOT_TOKEN=your_telegram_bot_token
TELEGRAM_CHAT_ID=your_telegram_chat_id
```

3. Load environment variables:
```bash
# On Linux/Mac
source .env

# On Windows (PowerShell)
Get-Content .env | ForEach-Object { $var = $_.Split('='); [Environment]::SetEnvironmentVariable($var[0], $var[1]) }
```

#### Option B: Edit the Config Class

Open `ftn_arbitrage_bot.py` and modify the `Config` class directly:

```python
@dataclass
class Config:
    GATEIO_API_KEY: str = "your_actual_api_key"
    GATEIO_SECRET: str = "your_actual_secret"
    # ... etc
```

### 4. Set Up Telegram Notifications (Optional)

1. Create a Telegram bot:
   - Message [@BotFather](https://t.me/botfather) on Telegram
   - Send `/newbot` and follow the instructions
   - Save the bot token you receive

2. Get your Chat ID:
   - Message your bot
   - Visit: `https://api.telegram.org/bot<YOUR_BOT_TOKEN>/getUpdates`
   - Find your chat ID in the response

3. Add credentials to your `.env` file or config

### 5. Configure Bot Parameters

Edit the `Config` class in `ftn_arbitrage_bot.py`:

```python
# Trading parameters
MIN_PROFIT_PERCENTAGE: float = 0.5      # Minimum profit % to trade
TRADE_AMOUNT_USDT: float = 100          # Amount per trade
MIN_BALANCE_ALERT_USDT: float = 50      # Alert threshold for USDT
MIN_BALANCE_ALERT_FTN: float = 25       # Alert threshold for FTN

# Bot behavior
DRY_RUN: bool = True                    # Set to False for live trading
SCAN_INTERVAL_SECONDS: float = 5.0      # How often to check prices
SLIPPAGE_TOLERANCE: float = 0.002       # 0.2% slippage buffer
```

### 6. Run the Bot

**Test Mode (Dry Run):**
```bash
poetry run python ftn_arbitrage_bot.py

# Or activate the virtual environment first
poetry shell
python ftn_arbitrage_bot.py
```

**Live Trading Mode:**
```python
# In ftn_arbitrage_bot.py, set:
DRY_RUN: bool = False
```
Then run:
```bash
poetry run python ftn_arbitrage_bot.py
```

## 📊 How It Works

### Arbitrage Detection

1. **Fetch Orderbooks**: Retrieves real-time orderbooks from both exchanges
2. **Calculate VWAP**: Computes executable prices based on orderbook depth
3. **Account for Costs**: Deducts trading fees (0.2% per trade) and slippage (0.2%)
4. **Find Opportunities**: Identifies when price difference exceeds minimum profit threshold

### Trade Execution

When an opportunity is detected:
- **Scenario 1**: Buy FTN on Gate.io → Sell FTN on MEXC
- **Scenario 2**: Buy FTN on MEXC → Sell FTN on Gate.io

Both trades execute simultaneously to lock in the arbitrage profit.

### Balance Management

- Maintains balances on both exchanges (no need to transfer between exchanges)
- Monitors USDT and FTN levels on each exchange
- Sends alerts when balances fall below configured thresholds
- You manually rebalance when needed

## ⚙️ Configuration Options

### Trading Parameters

| Parameter | Description | Default | Recommended |
|-----------|-------------|---------|-------------|
| `MIN_PROFIT_PERCENTAGE` | Minimum profit to execute trade | 0.5% | 0.3-1.0% |
| `TRADE_AMOUNT_USDT` | Trade size in USDT | 100 | 50-200 |
| `SCAN_INTERVAL_SECONDS` | Delay between scans | 5.0 | 3-10 |
| `SLIPPAGE_TOLERANCE` | Extra buffer for slippage | 0.2% | 0.1-0.5% |

### Balance Alerts

| Parameter | Description | Default |
|-----------|-------------|---------|
| `MIN_BALANCE_ALERT_USDT` | USDT threshold for alert | 50 |
| `MIN_BALANCE_ALERT_FTN` | FTN threshold for alert | 25 |

## 📱 Telegram Notifications

The bot sends notifications for:
- ✅ **Successful trades** with profit details
- 🎯 **Arbitrage opportunities** (when detected)
- ⚠️ **Low balance warnings** (hourly max)
- ❌ **Execution errors** or failures
- 🚀 **Bot startup** and shutdown

## 🔒 Security Best Practices

1. **API Keys**:
   - Create API keys with **SPOT trading only** permissions
   - **Disable withdrawal** permissions
   - Use IP whitelist if available
   - Never share your API keys

2. **Environment Variables**:
   - Always use `.env` file for credentials
   - Add `.env` to `.gitignore`
   - Never commit API keys to version control

3. **Start Small**:
   - Test with minimum amounts first
   - Use DRY_RUN mode extensively
   - Monitor the first few hours closely

4. **Risk Management**:
   - Don't use your entire portfolio
   - Set reasonable trade amounts
   - Keep emergency reserves

## 🐛 Troubleshooting

### Common Issues

**Bot won't start:**
- Check API keys are correct
- Verify internet connection
- Ensure exchanges are accessible from your location

**No opportunities detected:**
- Market might be efficient (normal)
- Try lowering `MIN_PROFIT_PERCENTAGE`
- Check if both exchanges have sufficient liquidity

**Orders fail:**
- Verify you have sufficient balance
- Check minimum order sizes on exchanges
- Ensure API keys have trading permissions

**Telegram not working:**
- Verify bot token and chat ID
- Test with: `https://api.telegram.org/bot<TOKEN>/getMe`
- Message your bot first to initiate chat

### Log Files

Check `arbitrage_bot.log` for detailed information:
```bash
tail -f arbitrage_bot.log
```

## 📈 Performance Monitoring

The bot logs:
- Every arbitrage opportunity detected
- All executed trades
- Balance checks every ~100 seconds
- Errors and warnings

Monitor these metrics:
- **Win rate**: % of profitable executions
- **Average profit**: Per trade profit amount
- **Frequency**: Opportunities per hour
- **Slippage**: Actual vs expected execution

## ⚠️ Important Notes

1. **Not Financial Advice**: This bot is for educational purposes. Use at your own risk.

2. **Market Risks**:
   - Prices can change rapidly during execution
   - Slippage may exceed estimates
   - Exchange outages can cause imbalances

3. **Exchange Fees**:
   - Default assumes 0.2% maker/taker fees
   - Check your actual fee tier on each exchange
   - VIP/higher volume users may have lower fees

4. **Regulatory Compliance**:
   - Ensure crypto trading is legal in your jurisdiction
   - Comply with tax reporting requirements
   - Understand exchange terms of service

5. **Maintenance**:
   - Monitor the bot regularly
   - Rebalance funds when alerted
   - Update dependencies periodically

## 🔧 Advanced Usage

### Customizing Trade Logic

You can modify the profit calculation in `check_arbitrage_opportunity()`:

```python
# Example: Add dynamic slippage based on volatility
def calculate_dynamic_slippage(self, orderbook):
    spread = orderbook['asks'][0][0] - orderbook['bids'][0][0]
    base_slippage = 0.002
    volatility_factor = spread / orderbook['asks'][0][0]
    return base_slippage + volatility_factor
```

### Multi-Pair Trading

To trade multiple pairs, create separate bot instances:

```bash
# Terminal 1
python ftn_arbitrage_bot.py  # FTN/USDT

# Terminal 2
# Modify config for different pair
python another_arbitrage_bot.py  # Different pair
```

### Running as a Service

**Linux (systemd):**

Create `/etc/systemd/system/ftn-arb-bot.service`:
```ini
[Unit]
Description=FTN Arbitrage Bot
After=network.target

[Service]
Type=simple
User=your_username
WorkingDirectory=/path/to/bot
ExecStart=/usr/bin/python3 /path/to/bot/ftn_arbitrage_bot.py
Restart=always

[Install]
WantedBy=multi-user.target
```

Then:
```bash
sudo systemctl enable ftn-arb-bot
sudo systemctl start ftn-arb-bot
```

## 📞 Support

For issues or questions:
1. Check the log file first
2. Review this README
3. Test API connectivity manually
4. Verify exchange status pages

## 📝 License

This project is provided as-is for educational purposes. Use at your own risk.

## 🙏 Acknowledgments

Built using:
- [CCXT](https://github.com/ccxt/ccxt) - Cryptocurrency exchange trading library
- [Requests](https://requests.readthedocs.io/) - HTTP library
- Python 3

---

**Happy Trading! 📈💰**

Remember: Past performance doesn't guarantee future results. Always test thoroughly and start small!
