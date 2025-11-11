"""
Balance Checker - Реальная проверка балансов через публичные API
Не требует API ключей для базовых запросов
"""

import requests
import time
from typing import Optional, Dict
import json

class BalanceChecker:
    """Класс для проверки балансов криптовалютных адресов"""
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
        
        # Публичные RPC endpoints (без API ключей)
        self.rpc_endpoints = {
            'ethereum': 'https://eth.llamarpc.com',
            'bsc': 'https://bsc-dataseed.binance.org',
            'polygon': 'https://polygon-rpc.com',
            'fantom': 'https://rpc.ftm.tools',
            'avalanche': 'https://api.avax.network/ext/bc/C/rpc',
            'moonriver': 'https://rpc.api.moonriver.moonbeam.network',
            'moonbeam': 'https://rpc.api.moonbeam.network',
            'cronos': 'https://evm.cronos.org'
        }
        
        # API endpoints для Bitcoin (публичные)
        self.bitcoin_apis = [
            'https://blockchain.info/q/addressbalance/',
            'https://blockstream.info/api/address/'
        ]
    
    def check_balance(self, address: str, network: str) -> Dict[str, any]:
        """
        Проверка баланса адреса
        
        Args:
            address: Адрес кошелька
            network: Название сети
        
        Returns:
            Dict с балансом и статусом
        """
        
        try:
            if network == 'bitcoin':
                return self._check_bitcoin_balance(address)
            elif network in self.rpc_endpoints:
                return self._check_evm_balance(address, network)
            else:
                return {'success': False, 'error': 'Неподдерживаемая сеть'}
        
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    def _check_evm_balance(self, address: str, network: str) -> Dict[str, any]:
        """Проверка баланса для EVM-совместимых сетей через RPC"""
        
        endpoint = self.rpc_endpoints.get(network)
        if not endpoint:
            return {'success': False, 'error': 'RPC endpoint не найден'}
        
        # JSON-RPC запрос
        payload = {
            "jsonrpc": "2.0",
            "method": "eth_getBalance",
            "params": [address, "latest"],
            "id": 1
        }
        
        try:
            response = self.session.post(
                endpoint,
                json=payload,
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                
                if 'result' in data:
                    # Конвертируем из Wei в основную валюту
                    balance_wei = int(data['result'], 16)
                    balance = balance_wei / 10**18
                    
                    # Определяем символ валюты
                    currency_symbol = self._get_currency_symbol(network)
                    
                    return {
                        'success': True,
                        'balance': balance,
                        'balance_wei': balance_wei,
                        'formatted': f"{balance:.6f} {currency_symbol}",
                        'has_balance': balance > 0,
                        'network': network
                    }
                else:
                    return {'success': False, 'error': data.get('error', 'Неизвестная ошибка')}
            else:
                return {'success': False, 'error': f'HTTP {response.status_code}'}
        
        except requests.exceptions.Timeout:
            return {'success': False, 'error': 'Timeout'}
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    def _check_bitcoin_balance(self, address: str) -> Dict[str, any]:
        """Проверка баланса Bitcoin через публичные API"""
        
        # Пробуем первый API
        try:
            url = f"{self.bitcoin_apis[0]}{address}"
            response = self.session.get(url, timeout=10)
            
            if response.status_code == 200:
                balance_satoshis = int(response.text.strip())
                balance_btc = balance_satoshis / 100000000
                
                return {
                    'success': True,
                    'balance': balance_btc,
                    'balance_satoshis': balance_satoshis,
                    'formatted': f"{balance_btc:.8f} BTC",
                    'has_balance': balance_btc > 0,
                    'network': 'bitcoin'
                }
        except:
            pass
        
        # Пробуем второй API
        try:
            url = f"{self.bitcoin_apis[1]}{address}"
            response = self.session.get(url, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                
                # Blockstream API возвращает chain_stats
                if 'chain_stats' in data:
                    balance_satoshis = data['chain_stats'].get('funded_txo_sum', 0) - \
                                     data['chain_stats'].get('spent_txo_sum', 0)
                    balance_btc = balance_satoshis / 100000000
                    
                    return {
                        'success': True,
                        'balance': balance_btc,
                        'balance_satoshis': balance_satoshis,
                        'formatted': f"{balance_btc:.8f} BTC",
                        'has_balance': balance_btc > 0,
                        'network': 'bitcoin'
                    }
        except:
            pass
        
        return {'success': False, 'error': 'Все Bitcoin API недоступны'}
    
    def _get_currency_symbol(self, network: str) -> str:
        """Получение символа валюты для сети"""
        symbols = {
            'ethereum': 'ETH',
            'bsc': 'BNB',
            'polygon': 'MATIC',
            'fantom': 'FTM',
            'avalanche': 'AVAX',
            'moonriver': 'MOVR',
            'moonbeam': 'GLMR',
            'cronos': 'CRO',
            'bitcoin': 'BTC'
        }
        return symbols.get(network, 'TOKEN')
    
    def check_multiple_balances(self, addresses: list, network: str, delay: float = 0.5) -> Dict[str, Dict]:
        """
        Проверка балансов для множества адресов
        
        Args:
            addresses: Список адресов
            network: Сеть
            delay: Задержка между запросами (секунды)
        
        Returns:
            Dict с результатами для каждого адреса
        """
        results = {}
        
        for address in addresses:
            results[address] = self.check_balance(address, network)
            time.sleep(delay)  # Задержка чтобы не перегружать API
        
        return results


# Тестирование
if __name__ == "__main__":
    checker = BalanceChecker()
    
    # Тестовые адреса (публичные известные адреса)
    test_addresses = {
        'ethereum': '0xde0b295669a9fd93d5f28d9ec85e40f4cb697bae',  # Ethereum Foundation
        'bitcoin': '1A1zP1eP5QGefi2DMPTfTL5SLmv7DivfNa',  # Genesis block
        'bsc': '0x8894e0a0c962cb723c1976a4421c95949be2d4e3',  # Binance Hot Wallet
    }
    
    print("🔍 Проверка балансов через публичные API:\n")
    
    for network, address in test_addresses.items():
        print(f"📊 {network.upper()}")
        print(f"   Адрес: {address}")
        
        result = checker.check_balance(address, network)
        
        if result['success']:
            print(f"   ✅ Баланс: {result['formatted']}")
            print(f"   💰 Есть средства: {'Да' if result['has_balance'] else 'Нет'}")
        else:
            print(f"   ❌ Ошибка: {result['error']}")
        
        print()
        time.sleep(1)  # Задержка между запросами
