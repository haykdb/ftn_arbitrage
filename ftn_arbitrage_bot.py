#!/usr/bin/env python3
"""
FTN/USDT Arbitrage Bot
Monitors Gate.io and MEXC for arbitrage opportunities
"""

import ccxt
import time
import asyncio
from datetime import datetime
from typing import Dict, Tuple, Optional
import requests
import json
import logging
from dataclasses import dataclass

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('arbitrage_bot.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


@dataclass
class Config:
    """Bot configuration"""
    # Exchange API credentials
    GATEIO_API_KEY: str = "YOUR_GATEIO_API_KEY"
    GATEIO_SECRET: str = "YOUR_GATEIO_SECRET"
    MEXC_API_KEY: str = "YOUR_MEXC_API_KEY"
    MEXC_SECRET: str = "YOUR_MEXC_SECRET"
    
    # Telegram settings
    TELEGRAM_BOT_TOKEN: str = "YOUR_TELEGRAM_BOT_TOKEN"
    TELEGRAM_CHAT_ID: str = "YOUR_TELEGRAM_CHAT_ID"
    
    # Trading parameters
    TRADING_PAIR: str = "FTN/USDT"
    MIN_PROFIT_PERCENTAGE: float = 0.5  # Minimum profit % to execute trade
    TRADE_AMOUNT_USDT: float = 100  # Amount per trade in USDT
    
    # Balance thresholds for alerts (in USDT value)
    MIN_BALANCE_ALERT_USDT: float = 50
    MIN_BALANCE_ALERT_FTN: float = 25  # in FTN quantity
    
    # Bot mode
    DRY_RUN: bool = True  # Set to False to execute real trades
    
    # Scan interval
    SCAN_INTERVAL_SECONDS: float = 5.0
    
    # Slippage tolerance
    SLIPPAGE_TOLERANCE: float = 0.002  # 0.2%


class ArbitrageBot:
    """Main arbitrage bot class"""
    
    def __init__(self, config: Config):
        self.config = config
        self.initialize_exchanges()
        self.last_alert_time = {}
        
    def initialize_exchanges(self):
        """Initialize exchange connections"""
        try:
            # Initialize Gate.io
            self.gateio = ccxt.gateio({
                'apiKey': self.config.GATEIO_API_KEY,
                'secret': self.config.GATEIO_SECRET,
                'enableRateLimit': True,
                'options': {'defaultType': 'spot'}
            })
            
            # Initialize MEXC
            self.mexc = ccxt.mexc({
                'apiKey': self.config.MEXC_API_KEY,
                'secret': self.config.MEXC_SECRET,
                'enableRateLimit': True,
                'options': {'defaultType': 'spot'}
            })
            
            logger.info("✅ Exchanges initialized successfully")
            
        except Exception as e:
            logger.error(f"❌ Failed to initialize exchanges: {e}")
            raise
    
    def send_telegram_alert(self, message: str):
        """Send alert to Telegram"""
        if not self.config.TELEGRAM_BOT_TOKEN or self.config.TELEGRAM_BOT_TOKEN == "YOUR_TELEGRAM_BOT_TOKEN":
            logger.warning("Telegram not configured, skipping alert")
            return
            
        try:
            url = f"https://api.telegram.org/bot{self.config.TELEGRAM_BOT_TOKEN}/sendMessage"
            data = {
                "chat_id": self.config.TELEGRAM_CHAT_ID,
                "text": message,
                "parse_mode": "HTML"
            }
            response = requests.post(url, data=data, timeout=10)
            if response.status_code == 200:
                logger.info("📱 Telegram alert sent")
            else:
                logger.warning(f"⚠️ Telegram alert failed: {response.text}")
        except Exception as e:
            logger.error(f"❌ Failed to send Telegram alert: {e}")
    
    def get_orderbook(self, exchange: ccxt.Exchange, symbol: str, limit: int = 20) -> Optional[Dict]:
        """Fetch orderbook from exchange"""
        try:
            orderbook = exchange.fetch_order_book(symbol, limit=limit)
            return orderbook
        except Exception as e:
            logger.error(f"❌ Failed to fetch orderbook from {exchange.id}: {e}")
            return None
    
    def calculate_vwap(self, orders: list, amount: float) -> Optional[float]:
        """
        Calculate VWAP for a given amount
        orders: list of [price, quantity] pairs
        amount: amount to buy/sell
        """
        if not orders:
            return None
            
        total_cost = 0
        total_quantity = 0
        
        for price, quantity in orders:
            if total_quantity >= amount:
                break
            
            available = min(quantity, amount - total_quantity)
            total_cost += price * available
            total_quantity += available
        
        if total_quantity < amount * 0.95:  # Need at least 95% of desired amount
            return None
            
        return total_cost / total_quantity if total_quantity > 0 else None
    
    def get_trading_fees(self, exchange: ccxt.Exchange) -> float:
        """Get trading fee for exchange"""
        # Default fees (you should verify these with your actual trading tier)
        fees = {
            'gateio': 0.002,  # 0.2% for spot trading
            'mexc': 0.002     # 0.2% for spot trading
        }
        return fees.get(exchange.id, 0.002)
    
    def check_arbitrage_opportunity(self) -> Optional[Dict]:
        """Check for arbitrage opportunities between exchanges"""
        
        # Fetch orderbooks
        gateio_book = self.get_orderbook(self.gateio, self.config.TRADING_PAIR)
        mexc_book = self.get_orderbook(self.mexc, self.config.TRADING_PAIR)
        
        if not gateio_book or not mexc_book:
            return None
        
        # Calculate amount in FTN tokens
        # Use mid-price as estimate for conversion
        gate_mid = (gateio_book['bids'][0][0] + gateio_book['asks'][0][0]) / 2
        amount_ftn = self.config.TRADE_AMOUNT_USDT / gate_mid
        
        # Calculate VWAP for buying on each exchange
        gate_buy_vwap = self.calculate_vwap(gateio_book['asks'], amount_ftn)
        mexc_buy_vwap = self.calculate_vwap(mexc_book['asks'], amount_ftn)
        
        # Calculate VWAP for selling on each exchange
        gate_sell_vwap = self.calculate_vwap(gateio_book['bids'], amount_ftn)
        mexc_sell_vwap = self.calculate_vwap(mexc_book['bids'], amount_ftn)
        
        if not all([gate_buy_vwap, mexc_buy_vwap, gate_sell_vwap, mexc_sell_vwap]):
            logger.warning("⚠️ Insufficient liquidity in orderbooks")
            return None
        
        # Get trading fees
        gate_fee = self.get_trading_fees(self.gateio)
        mexc_fee = self.get_trading_fees(self.mexc)
        
        # Scenario 1: Buy on Gate.io, Sell on MEXC
        buy_gate_cost = gate_buy_vwap * (1 + gate_fee)
        sell_mexc_revenue = mexc_sell_vwap * (1 - mexc_fee)
        profit_1 = (sell_mexc_revenue - buy_gate_cost) / buy_gate_cost * 100
        
        # Scenario 2: Buy on MEXC, Sell on Gate.io
        buy_mexc_cost = mexc_buy_vwap * (1 + mexc_fee)
        sell_gate_revenue = gate_sell_vwap * (1 - gate_fee)
        profit_2 = (sell_gate_revenue - buy_mexc_cost) / buy_mexc_cost * 100
        
        # Apply slippage tolerance
        profit_1 -= self.config.SLIPPAGE_TOLERANCE * 100
        profit_2 -= self.config.SLIPPAGE_TOLERANCE * 100
        
        # Check if either scenario is profitable
        if profit_1 >= self.config.MIN_PROFIT_PERCENTAGE:
            return {
                'type': 'buy_gate_sell_mexc',
                'buy_exchange': 'gateio',
                'sell_exchange': 'mexc',
                'buy_price': gate_buy_vwap,
                'sell_price': mexc_sell_vwap,
                'profit_percentage': profit_1,
                'amount_ftn': amount_ftn,
                'expected_profit_usdt': (sell_mexc_revenue - buy_gate_cost) * amount_ftn
            }
        elif profit_2 >= self.config.MIN_PROFIT_PERCENTAGE:
            return {
                'type': 'buy_mexc_sell_gate',
                'buy_exchange': 'mexc',
                'sell_exchange': 'gateio',
                'buy_price': mexc_buy_vwap,
                'sell_price': gate_sell_vwap,
                'profit_percentage': profit_2,
                'amount_ftn': amount_ftn,
                'expected_profit_usdt': (sell_gate_revenue - buy_mexc_cost) * amount_ftn
            }
        
        return None
    
    def get_balances(self) -> Dict:
        """Get balances from both exchanges"""
        try:
            gate_balance = self.gateio.fetch_balance()
            mexc_balance = self.mexc.fetch_balance()
            
            balances = {
                'gateio': {
                    'USDT': gate_balance.get('USDT', {}).get('free', 0),
                    'FTN': gate_balance.get('FTN', {}).get('free', 0)
                },
                'mexc': {
                    'USDT': mexc_balance.get('USDT', {}).get('free', 0),
                    'FTN': mexc_balance.get('FTN', {}).get('free', 0)
                }
            }
            
            return balances
            
        except Exception as e:
            logger.error(f"❌ Failed to fetch balances: {e}")
            return None
    
    def check_balance_alerts(self, balances: Dict, current_price: float):
        """Check if balances are low and send alerts"""
        if not balances:
            return
        
        alerts = []
        
        for exchange_name, balance in balances.items():
            usdt = balance['USDT']
            ftn = balance['FTN']
            ftn_value_usdt = ftn * current_price
            
            # Check USDT balance
            if usdt < self.config.MIN_BALANCE_ALERT_USDT:
                alert_key = f"{exchange_name}_usdt_low"
                # Only alert once per hour
                if alert_key not in self.last_alert_time or \
                   time.time() - self.last_alert_time[alert_key] > 3600:
                    alerts.append(f"⚠️ <b>{exchange_name.upper()}</b> USDT balance low: {usdt:.2f} USDT")
                    self.last_alert_time[alert_key] = time.time()
            
            # Check FTN balance
            if ftn < self.config.MIN_BALANCE_ALERT_FTN:
                alert_key = f"{exchange_name}_ftn_low"
                if alert_key not in self.last_alert_time or \
                   time.time() - self.last_alert_time[alert_key] > 3600:
                    alerts.append(f"⚠️ <b>{exchange_name.upper()}</b> FTN balance low: {ftn:.4f} FTN (~{ftn_value_usdt:.2f} USDT)")
                    self.last_alert_time[alert_key] = time.time()
        
        if alerts:
            message = "🔔 <b>Balance Alert</b>\n\n" + "\n".join(alerts)
            message += "\n\n💡 Please rebalance funds between exchanges."
            self.send_telegram_alert(message)
    
    def execute_arbitrage(self, opportunity: Dict) -> bool:
        """Execute arbitrage trades"""
        
        if self.config.DRY_RUN:
            logger.info(f"🔥 DRY RUN - Would execute arbitrage:")
            logger.info(f"   Buy {opportunity['amount_ftn']:.4f} FTN on {opportunity['buy_exchange']} @ {opportunity['buy_price']:.4f}")
            logger.info(f"   Sell {opportunity['amount_ftn']:.4f} FTN on {opportunity['sell_exchange']} @ {opportunity['sell_price']:.4f}")
            logger.info(f"   Expected profit: {opportunity['expected_profit_usdt']:.2f} USDT ({opportunity['profit_percentage']:.2f}%)")
            return True
        
        try:
            buy_exchange = self.gateio if opportunity['buy_exchange'] == 'gateio' else self.mexc
            sell_exchange = self.mexc if opportunity['sell_exchange'] == 'mexc' else self.gateio
            
            # Execute buy order
            logger.info(f"📊 Executing BUY on {opportunity['buy_exchange']}...")
            buy_order = buy_exchange.create_market_buy_order(
                self.config.TRADING_PAIR,
                opportunity['amount_ftn']
            )
            
            # Execute sell order
            logger.info(f"📊 Executing SELL on {opportunity['sell_exchange']}...")
            sell_order = sell_exchange.create_market_sell_order(
                self.config.TRADING_PAIR,
                opportunity['amount_ftn']
            )
            
            # Send success notification
            message = f"✅ <b>Arbitrage Executed!</b>\n\n"
            message += f"Buy: {opportunity['amount_ftn']:.4f} FTN on {opportunity['buy_exchange'].upper()}\n"
            message += f"Sell: {opportunity['amount_ftn']:.4f} FTN on {opportunity['sell_exchange'].upper()}\n"
            message += f"Expected Profit: {opportunity['expected_profit_usdt']:.2f} USDT ({opportunity['profit_percentage']:.2f}%)\n"
            message += f"Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
            
            self.send_telegram_alert(message)
            
            logger.info(f"✅ Arbitrage executed successfully!")
            logger.info(f"   Buy order: {buy_order}")
            logger.info(f"   Sell order: {sell_order}")
            
            return True
            
        except Exception as e:
            logger.error(f"❌ Failed to execute arbitrage: {e}")
            error_msg = f"❌ <b>Arbitrage Execution Failed!</b>\n\nError: {str(e)}"
            self.send_telegram_alert(error_msg)
            return False
    
    def run(self):
        """Main bot loop"""
        logger.info("🚀 Starting FTN/USDT Arbitrage Bot")
        logger.info(f"📊 Trading pair: {self.config.TRADING_PAIR}")
        logger.info(f"💰 Trade amount: {self.config.TRADE_AMOUNT_USDT} USDT")
        logger.info(f"📈 Min profit: {self.config.MIN_PROFIT_PERCENTAGE}%")
        logger.info(f"🔧 Mode: {'DRY RUN' if self.config.DRY_RUN else 'LIVE TRADING'}")
        
        # Send startup notification
        startup_msg = f"🚀 <b>Arbitrage Bot Started</b>\n\n"
        startup_msg += f"Pair: {self.config.TRADING_PAIR}\n"
        startup_msg += f"Mode: {'DRY RUN' if self.config.DRY_RUN else '⚠️ LIVE TRADING'}\n"
        startup_msg += f"Min Profit: {self.config.MIN_PROFIT_PERCENTAGE}%"
        self.send_telegram_alert(startup_msg)
        
        iteration = 0
        
        try:
            while True:
                iteration += 1
                
                # Check for arbitrage opportunity
                opportunity = self.check_arbitrage_opportunity()
                
                if opportunity:
                    logger.info(f"🎯 Arbitrage opportunity found!")
                    logger.info(f"   Type: {opportunity['type']}")
                    logger.info(f"   Profit: {opportunity['profit_percentage']:.2f}% ({opportunity['expected_profit_usdt']:.2f} USDT)")
                    
                    # Execute arbitrage
                    self.execute_arbitrage(opportunity)
                else:
                    if iteration % 10 == 0:  # Log every 10 iterations
                        logger.info(f"🔍 No arbitrage opportunity (iteration {iteration})")
                
                # Check balances every 20 iterations (approximately every 100 seconds)
                if iteration % 20 == 0:
                    balances = self.get_balances()
                    if balances:
                        logger.info(f"💼 Balances:")
                        for exchange, balance in balances.items():
                            logger.info(f"   {exchange.upper()}: {balance['USDT']:.2f} USDT, {balance['FTN']:.4f} FTN")
                        
                        # Get current price for balance alert calculation
                        orderbook = self.get_orderbook(self.gateio, self.config.TRADING_PAIR)
                        if orderbook:
                            current_price = (orderbook['bids'][0][0] + orderbook['asks'][0][0]) / 2
                            self.check_balance_alerts(balances, current_price)
                
                # Wait before next scan
                time.sleep(self.config.SCAN_INTERVAL_SECONDS)
                
        except KeyboardInterrupt:
            logger.info("🛑 Bot stopped by user")
            self.send_telegram_alert("🛑 <b>Arbitrage Bot Stopped</b>\n\nManually stopped by user.")
        except Exception as e:
            logger.error(f"❌ Fatal error: {e}")
            self.send_telegram_alert(f"❌ <b>Bot Crashed!</b>\n\nError: {str(e)}")
            raise


def main():
    """Main entry point"""
    # Load configuration
    config = Config()
    
    # Override with environment variables if available
    import os
    config.GATEIO_API_KEY = os.getenv('GATEIO_API_KEY', config.GATEIO_API_KEY)
    config.GATEIO_SECRET = os.getenv('GATEIO_SECRET', config.GATEIO_SECRET)
    config.MEXC_API_KEY = os.getenv('MEXC_API_KEY', config.MEXC_API_KEY)
    config.MEXC_SECRET = os.getenv('MEXC_SECRET', config.MEXC_SECRET)
    config.TELEGRAM_BOT_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN', config.TELEGRAM_BOT_TOKEN)
    config.TELEGRAM_CHAT_ID = os.getenv('TELEGRAM_CHAT_ID', config.TELEGRAM_CHAT_ID)
    
    # Create and run bot
    bot = ArbitrageBot(config)
    bot.run()


if __name__ == "__main__":
    main()
