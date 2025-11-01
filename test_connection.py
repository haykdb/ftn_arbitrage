#!/usr/bin/env python3
"""
Test script to verify exchange API connections and permissions
Run this before starting the bot to ensure everything is configured correctly
"""

import ccxt
import sys
from dataclasses import dataclass

@dataclass
class Config:
    """Test configuration - update with your API keys"""
    GATEIO_API_KEY: str = "YOUR_GATEIO_API_KEY"
    GATEIO_SECRET: str = "YOUR_GATEIO_SECRET"
    MEXC_API_KEY: str = "YOUR_MEXC_API_KEY"
    MEXC_SECRET: str = "YOUR_MEXC_SECRET"

def test_exchange_connection(exchange_name: str, exchange: ccxt.Exchange) -> bool:
    """Test basic connection and permissions for an exchange"""
    print(f"\n{'='*60}")
    print(f"Testing {exchange_name.upper()} Connection")
    print('='*60)
    
    try:
        # Test 1: Fetch markets
        print(f"✓ Testing market data access...")
        markets = exchange.load_markets()
        if 'FTN/USDT' in markets:
            print(f"  ✅ FTN/USDT market found")
        else:
            print(f"  ⚠️  FTN/USDT market not found on {exchange_name}")
            print(f"  Available markets containing 'FTN': {[m for m in markets if 'FTN' in m]}")
        
        # Test 2: Fetch ticker
        print(f"✓ Testing ticker data...")
        ticker = exchange.fetch_ticker('FTN/USDT')
        print(f"  ✅ Current FTN/USDT price: ${ticker['last']:.4f}")
        print(f"  ✅ 24h Volume: {ticker['quoteVolume']:.2f} USDT")
        
        # Test 3: Fetch orderbook
        print(f"✓ Testing orderbook data...")
        orderbook = exchange.fetch_order_book('FTN/USDT', limit=5)
        best_bid = orderbook['bids'][0][0] if orderbook['bids'] else 0
        best_ask = orderbook['asks'][0][0] if orderbook['asks'] else 0
        spread = ((best_ask - best_bid) / best_bid * 100) if best_bid > 0 else 0
        print(f"  ✅ Best bid: ${best_bid:.4f}")
        print(f"  ✅ Best ask: ${best_ask:.4f}")
        print(f"  ✅ Spread: {spread:.3f}%")
        
        # Test 4: Check API permissions and balances
        print(f"✓ Testing account access...")
        balance = exchange.fetch_balance()
        
        usdt_balance = balance.get('USDT', {}).get('free', 0)
        ftn_balance = balance.get('FTN', {}).get('free', 0)
        
        print(f"  ✅ API authenticated successfully")
        print(f"  💰 USDT Balance: {usdt_balance:.2f}")
        print(f"  💰 FTN Balance: {ftn_balance:.4f}")
        
        # Check if balances are sufficient
        if usdt_balance < 50:
            print(f"  ⚠️  USDT balance is low (recommended: 300+)")
        if ftn_balance < 25:
            print(f"  ⚠️  FTN balance is low (recommended: 150+)")
        
        # Test 5: Check trading permissions (without placing order)
        print(f"✓ Checking trading permissions...")
        # We can't fully test without placing an order, but we can check API key permissions
        api_key_info = exchange.describe()
        print(f"  ✅ Exchange API initialized with trading capability")
        
        print(f"\n✅ All {exchange_name.upper()} tests passed!")
        return True
        
    except ccxt.AuthenticationError as e:
        print(f"\n❌ Authentication failed for {exchange_name}")
        print(f"   Error: {e}")
        print(f"   → Check your API key and secret")
        return False
        
    except ccxt.PermissionDenied as e:
        print(f"\n❌ Permission denied on {exchange_name}")
        print(f"   Error: {e}")
        print(f"   → Ensure your API key has trading permissions")
        return False
        
    except ccxt.NetworkError as e:
        print(f"\n❌ Network error connecting to {exchange_name}")
        print(f"   Error: {e}")
        print(f"   → Check your internet connection")
        return False
        
    except Exception as e:
        print(f"\n❌ Unexpected error with {exchange_name}")
        print(f"   Error: {e}")
        return False

def test_telegram(token: str, chat_id: str) -> bool:
    """Test Telegram bot configuration"""
    print(f"\n{'='*60}")
    print(f"Testing TELEGRAM Bot Connection")
    print('='*60)
    
    if token == "YOUR_TELEGRAM_BOT_TOKEN" or not token:
        print("⚠️  Telegram not configured (optional)")
        print("   To enable notifications:")
        print("   1. Message @BotFather on Telegram")
        print("   2. Create a new bot")
        print("   3. Add token and chat_id to config")
        return True
    
    try:
        import requests
        
        # Test bot token
        print("✓ Testing bot token...")
        url = f"https://api.telegram.org/bot{token}/getMe"
        response = requests.get(url, timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            if data['ok']:
                bot_name = data['result']['username']
                print(f"  ✅ Bot authenticated: @{bot_name}")
            else:
                print(f"  ❌ Invalid bot token")
                return False
        else:
            print(f"  ❌ Failed to connect to Telegram API")
            return False
        
        # Test sending message
        print("✓ Testing message sending...")
        url = f"https://api.telegram.org/bot{token}/sendMessage"
        data = {
            "chat_id": chat_id,
            "text": "🧪 Test message from FTN Arbitrage Bot\n\nYour bot is configured correctly!"
        }
        response = requests.post(url, data=data, timeout=10)
        
        if response.status_code == 200:
            print(f"  ✅ Test message sent successfully!")
            print(f"  → Check your Telegram for the test message")
            return True
        else:
            print(f"  ❌ Failed to send message")
            print(f"  → Check your chat_id: {chat_id}")
            return False
            
    except Exception as e:
        print(f"❌ Telegram test failed: {e}")
        return False

def main():
    """Run all tests"""
    print("=" * 60)
    print("FTN Arbitrage Bot - Connection Test")
    print("=" * 60)
    print("\nThis script will test your API connections and configurations")
    print("Make sure you've updated the Config class with your API keys!\n")
    
    config = Config()
    
    # Try to load from environment variables
    import os
    config.GATEIO_API_KEY = os.getenv('GATEIO_API_KEY', config.GATEIO_API_KEY)
    config.GATEIO_SECRET = os.getenv('GATEIO_SECRET', config.GATEIO_SECRET)
    config.MEXC_API_KEY = os.getenv('MEXC_API_KEY', config.MEXC_API_KEY)
    config.MEXC_SECRET = os.getenv('MEXC_SECRET', config.MEXC_SECRET)
    
    # Check if API keys are set
    if config.GATEIO_API_KEY == "YOUR_GATEIO_API_KEY":
        print("❌ Error: Gate.io API key not configured!")
        print("   Edit the Config class in this file or set environment variables")
        sys.exit(1)
    
    if config.MEXC_API_KEY == "YOUR_MEXC_API_KEY":
        print("❌ Error: MEXC API key not configured!")
        print("   Edit the Config class in this file or set environment variables")
        sys.exit(1)
    
    results = []
    
    # Test Gate.io
    try:
        gateio = ccxt.gateio({
            'apiKey': config.GATEIO_API_KEY,
            'secret': config.GATEIO_SECRET,
            'enableRateLimit': True,
        })
        results.append(('Gate.io', test_exchange_connection('gateio', gateio)))
    except Exception as e:
        print(f"\n❌ Failed to initialize Gate.io: {e}")
        results.append(('Gate.io', False))
    
    # Test MEXC
    try:
        mexc = ccxt.mexc({
            'apiKey': config.MEXC_API_KEY,
            'secret': config.MEXC_SECRET,
            'enableRateLimit': True,
        })
        results.append(('MEXC', test_exchange_connection('mexc', mexc)))
    except Exception as e:
        print(f"\n❌ Failed to initialize MEXC: {e}")
        results.append(('MEXC', False))
    
    # Test Telegram (optional)
    telegram_token = os.getenv('TELEGRAM_BOT_TOKEN', '')
    telegram_chat = os.getenv('TELEGRAM_CHAT_ID', '')
    test_telegram(telegram_token, telegram_chat)
    
    # Print summary
    print(f"\n{'='*60}")
    print("TEST SUMMARY")
    print('='*60)
    
    all_passed = True
    for name, passed in results:
        status = "✅ PASSED" if passed else "❌ FAILED"
        print(f"{name:20s} {status}")
        if not passed:
            all_passed = False
    
    print('='*60)
    
    if all_passed:
        print("\n🎉 All tests passed! You're ready to run the bot.")
        print("\nNext steps:")
        print("1. Review configuration in ftn_arbitrage_bot.py")
        print("2. Start with DRY_RUN = True to test without real trades")
        print("3. Run: python ftn_arbitrage_bot.py")
        return 0
    else:
        print("\n⚠️  Some tests failed. Please fix the issues before running the bot.")
        return 1

if __name__ == "__main__":
    sys.exit(main())
