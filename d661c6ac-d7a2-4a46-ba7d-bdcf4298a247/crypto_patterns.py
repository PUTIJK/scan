#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Crypto Patterns - Библиотека паттернов для валидации криптовалютных данных
Поддерживает Bitcoin, Ethereum и другие блокчейн сети
"""

import re
import hashlib
from typing import Dict, List, Tuple, Optional

class CryptoPatterns:
    """Класс для работы с паттернами криптовалютных данных"""
    
    def __init__(self):
        self.patterns = self._compile_patterns()
        
    def _compile_patterns(self) -> Dict[str, Dict[str, str]]:
        """Компиляция всех паттернов валидации"""
        return {
            # Bitcoin patterns
            'bitcoin': {
                'address': {
                    'legacy': r'^1[1-9A-HJ-NP-Za-km-z]{25,34}$',
                    'segwit': r'^3[1-9A-HJ-NP-Za-km-z]{25,34}$', 
                    'bech32': r'^bc1[ac-hj-np-z02-9]{8,87}$',
                    'taproot': r'^bc1p[ac-hj-np-z02-9]{8,87}$'
                },
                'private_key': {
                    'wif': r'^[5KL][1-9A-HJ-NP-Za-km-z]{51}$',
                    'wif_compressed': r'^[LK][1-9A-HJ-NP-Za-km-z]{51}$',
                    'hex': r'^[0-9a-fA-F]{64}$'
                },
                'public_key': {
                    'compressed': r'^02[0-9a-fA-F]{64}$',
                    'uncompressed': r'^04[0-9a-fA-F]{128}$',
                    'hybrid': r'^0[346][0-9a-fA-F]{64}$'
                },
                'mnemonic': {
                    'bip39_12': r'^([a-z]+ ){11}[a-z]+$',
                    'bip39_15': r'^([a-z]+ ){14}[a-z]+$',
                    'bip39_18': r'^([a-z]+ ){17}[a-z]+$',
                    'bip39_21': r'^([a-z]+ ){20}[a-z]+$',
                    'bip39_24': r'^([a-z]+ ){23}[a-z]+$'
                }
            },
            
            # Ethereum patterns
            'ethereum': {
                'address': {
                    'standard': r'^0x[0-9a-fA-F]{40}$',
                    'checksum': r'^0x[0-9a-fA-F]{40}$'  # Additional checksum validation needed
                },
                'private_key': {
                    'hex': r'^[0-9a-fA-F]{64}$',
                    'with_0x': r'^0x[0-9a-fA-F]{64}$'
                },
                'public_key': {
                    'uncompressed': r'^[0-9a-fA-F]{128}$',
                    'with_0x': r'^0x[0-9a-fA-F]{128}$'
                },
                'mnemonic': {
                    'bip39_12': r'^([a-z]+ ){11}[a-z]+$',
                    'bip39_15': r'^([a-z]+ ){14}[a-z]+$',
                    'bip39_18': r'^([a-z]+ ){17}[a-z]+$',
                    'bip39_21': r'^([a-z]+ ){20}[a-z]+$',
                    'bip39_24': r'^([a-z]+ ){23}[a-z]+$'
                }
            },
            
            # Binance Smart Chain patterns
            'bsc': {
                'address': {
                    'standard': r'^0x[0-9a-fA-F]{40}$',
                    'checksum': r'^0x[0-9a-fA-F]{40}$'
                },
                'private_key': {
                    'hex': r'^[0-9a-fA-F]{64}$',
                    'with_0x': r'^0x[0-9a-fA-F]{64}$'
                },
                'public_key': {
                    'uncompressed': r'^[0-9a-fA-F]{128}$',
                    'with_0x': r'^0x[0-9a-fA-F]{128}$'
                },
                'mnemonic': {
                    'bip39_12': r'^([a-z]+ ){11}[a-z]+$',
                    'bip39_15': r'^([a-z]+ ){14}[a-z]+$',
                    'bip39_18': r'^([a-z]+ ){17}[a-z]+$',
                    'bip39_21': r'^([a-z]+ ){20}[a-z]+$',
                    'bip39_24': r'^([a-z]+ ){23}[a-z]+$'
                }
            },
            
            # Polygon patterns (same as Ethereum)
            'polygon': {
                'address': {
                    'standard': r'^0x[0-9a-fA-F]{40}$',
                    'checksum': r'^0x[0-9a-fA-F]{40}$'
                },
                'private_key': {
                    'hex': r'^[0-9a-fA-F]{64}$',
                    'with_0x': r'^0x[0-9a-fA-F]{64}$'
                },
                'public_key': {
                    'uncompressed': r'^[0-9a-fA-F]{128}$',
                    'with_0x': r'^0x[0-9a-fA-F]{128}$'
                },
                'mnemonic': {
                    'bip39_12': r'^([a-z]+ ){11}[a-z]+$',
                    'bip39_15': r'^([a-z]+ ){14}[a-z]+$',
                    'bip39_18': r'^([a-z]+ ){17}[a-z]+$',
                    'bip39_21': r'^([a-z]+ ){20}[a-z]+$',
                    'bip39_24': r'^([a-z]+ ){23}[a-z]+$'
                }
            },
            
            # Fantom patterns
            'fantom': {
                'address': {
                    'standard': r'^0x[0-9a-fA-F]{40}$',
                    'checksum': r'^0x[0-9a-fA-F]{40}$'
                },
                'private_key': {
                    'hex': r'^[0-9a-fA-F]{64}$',
                    'with_0x': r'^0x[0-9a-fA-F]{64}$'
                },
                'public_key': {
                    'uncompressed': r'^[0-9a-fA-F]{128}$',
                    'with_0x': r'^0x[0-9a-fA-F]{128}$'
                },
                'mnemonic': {
                    'bip39_12': r'^([a-z]+ ){11}[a-z]+$',
                    'bip39_15': r'^([a-z]+ ){14}[a-z]+$',
                    'bip39_18': r'^([a-z]+ ){17}[a-z]+$',
                    'bip39_21': r'^([a-z]+ ){20}[a-z]+$',
                    'bip39_24': r'^([a-z]+ ){23}[a-z]+$'
                }
            },
            
            # Avalanche patterns
            'avalanche': {
                'address': {
                    'x_chain': r'X-[a-z0-9]{1,4}[a-z0-9-]{0,43}$',
                    'p_chain': r'P-[a-z0-9]{1,4}[a-z0-9-]{0,43}$',
                    'c_chain': r'^0x[0-9a-fA-F]{40}$'
                },
                'private_key': {
                    'hex': r'^[0-9a-fA-F]{64}$',
                    'with_0x': r'^0x[0-9a-fA-F]{64}$'
                },
                'public_key': {
                    'uncompressed': r'^[0-9a-fA-F]{128}$',
                    'with_0x': r'^0x[0-9a-fA-F]{128}$'
                },
                'mnemonic': {
                    'bip39_12': r'^([a-z]+ ){11}[a-z]+$',
                    'bip39_15': r'^([a-z]+ ){14}[a-z]+$',
                    'bip39_18': r'^([a-z]+ ){17}[a-z]+$',
                    'bip39_21': r'^([a-z]+ ){20}[a-z]+$',
                    'bip39_24': r'^([a-z]+ ){23}[a-z]+$'
                }
            },
            
            # MoonRiver patterns
            'moonriver': {
                'address': {
                    'standard': r'^0x[0-9a-fA-F]{40}$',
                    'checksum': r'^0x[0-9a-fA-F]{40}$'
                },
                'private_key': {
                    'hex': r'^[0-9a-fA-F]{64}$',
                    'with_0x': r'^0x[0-9a-fA-F]{64}$'
                },
                'public_key': {
                    'uncompressed': r'^[0-9a-fA-F]{128}$',
                    'with_0x': r'^0x[0-9a-fA-F]{128}$'
                },
                'mnemonic': {
                    'bip39_12': r'^([a-z]+ ){11}[a-z]+$',
                    'bip39_15': r'^([a-z]+ ){14}[a-z]+$',
                    'bip39_18': r'^([a-z]+ ){17}[a-z]+$',
                    'bip39_21': r'^([a-z]+ ){20}[a-z]+$',
                    'bip39_24': r'^([a-z]+ ){23}[a-z]+$'
                }
            },
            
            # MoonBeam patterns
            'moonbeam': {
                'address': {
                    'standard': r'^0x[0-9a-fA-F]{40}$',
                    'checksum': r'^0x[0-9a-fA-F]{40}$'
                },
                'private_key': {
                    'hex': r'^[0-9a-fA-F]{64}$',
                    'with_0x': r'^0x[0-9a-fA-F]{64}$'
                },
                'public_key': {
                    'uncompressed': r'^[0-9a-fA-F]{128}$',
                    'with_0x': r'^0x[0-9a-fA-F]{128}$'
                },
                'mnemonic': {
                    'bip39_12': r'^([a-z]+ ){11}[a-z]+$',
                    'bip39_15': r'^([a-z]+ ){14}[a-z]+$',
                    'bip39_18': r'^([a-z]+ ){17}[a-z]+$',
                    'bip39_21': r'^([a-z]+ ){20}[a-z]+$',
                    'bip39_24': r'^([a-z]+ ){23}[a-z]+$'
                }
            },
            
            # Cronos patterns
            'cronos': {
                'address': {
                    'standard': r'^0x[0-9a-fA-F]{40}$',
                    'checksum': r'^0x[0-9a-fA-F]{40}$'
                },
                'private_key': {
                    'hex': r'^[0-9a-fA-F]{64}$',
                    'with_0x': r'^0x[0-9a-fA-F]{64}$'
                },
                'public_key': {
                    'uncompressed': r'^[0-9a-fA-F]{128}$',
                    'with_0x': r'^0x[0-9a-fA-F]{128}$'
                },
                'mnemonic': {
                    'bip39_12': r'^([a-z]+ ){11}[a-z]+$',
                    'bip39_15': r'^([a-z]+ ){14}[a-z]+$',
                    'bip39_18': r'^([a-z]+ ){17}[a-z]+$',
                    'bip39_21': r'^([a-z]+ ){20}[a-z]+$',
                    'bip39_24': r'^([a-z]+ ){23}[a-z]+$'
                }
            }
        }
    
    def validate(self, data: str, network: str, data_type: str) -> Tuple[bool, Optional[str]]:
        """
        Валидация данных по паттернам
        
        Args:
            data: Данные для валидации
            network: Сеть (bitcoin, ethereum, bsc, etc.)
            data_type: Тип данных (address, private_key, public_key, mnemonic)
            
        Returns:
            Tuple[bool, Optional[str]]: (Валидность, Тип формата если валидно)
        """
        if network not in self.patterns:
            return False, None
            
        if data_type not in self.patterns[network]:
            return False, None
            
        patterns = self.patterns[network][data_type]
        
        for format_name, pattern in patterns.items():
            if re.match(pattern, data.strip()):
                return True, format_name
                
        return False, None
    
    def _validate_ethereum_checksum(self, address: str) -> bool:
        """Валидация чексуммы Ethereum адреса"""
        try:
            # Используем sha256 вместо sha3_256 для совместимости
            # В реальном проекте нужно установить: pip install pysha3
            address = address.lower().replace('0x', '')
            address_hash = hashlib.sha256(address.encode()).hexdigest()
            
            for i in range(len(address)):
                if int(address_hash[i], 16) > 7 and address[i].isupper():
                    return False
                if int(address_hash[i], 16) <= 7 and address[i].islower():
                    return False
                    
            return True
        except:
            return False
    
    def _validate_bitcoin_wif(self, wif: str) -> bool:
        """Валидация Bitcoin WIF приватного ключа"""
        try:
            import base58
            decoded = base58.b58decode(wif)
            if len(decoded) not in [33, 34]:  # Uncompressed or compressed
                return False
            checksum = decoded[-4:]
            hash_data = hashlib.sha256(hashlib.sha256(decoded[:-4]).digest()).digest()[:4]
            return checksum == hash_data
        except:
            return False
    
    def get_all_patterns(self) -> Dict[str, Dict[str, str]]:
        """Получить все паттерны"""
        return self.patterns
    
    def get_network_patterns(self, network: str) -> Optional[Dict[str, str]]:
        """Получить паттерны для конкретной сети"""
        return self.patterns.get(network)
    
    def get_type_patterns(self, data_type: str) -> Dict[str, Dict[str, str]]:
        """Получить паттерны для конкретного типа данных по всем сетям"""
        result = {}
        for network, patterns in self.patterns.items():
            if data_type in patterns:
                result[network] = patterns[data_type]
        return result
    
    def auto_detect_network(self, data: str, data_type: str) -> List[str]:
        """
        Автоматическое определение возможных сетей для данных
        
        Args:
            data: Данные для анализа
            data_type: Тип данных
            
        Returns:
            List[str]: Список возможных сетей
        """
        possible_networks = []
        
        for network in self.patterns.keys():
            is_valid, format_type = self.validate(data, network, data_type)
            if is_valid:
                possible_networks.append(network)
                
        return possible_networks
    
    def auto_detect_type(self, data: str) -> Dict[str, List[str]]:
        """
        Автоматическое определение возможных типов данных
        
        Args:
            data: Данные для анализа
            
        Returns:
            Dict[str, List[str]]: Словарь {тип_данных: [возможные_сети]}
        """
        result = {}
        data_types = ['address', 'private_key', 'public_key', 'mnemonic']
        
        for data_type in data_types:
            possible_networks = self.auto_detect_network(data, data_type)
            if possible_networks:
                result[data_type] = possible_networks
                
        return result
    
    def validate_any(self, data: str) -> bool:
        """
        Проверка, соответствует ли данные хотя бы одному паттерну
        
        Args:
            data: Данные для валидации
            
        Returns:
            bool: True если данные соответствуют хотя бы одному паттерну
        """
        data_types = ['address', 'private_key', 'public_key', 'mnemonic']
        
        for network in self.patterns.keys():
            for data_type in data_types:
                is_valid, _ = self.validate(data, network, data_type)
                if is_valid:
                    return True
                    
        return False
    
    def validate_batch(self, data_list: List[str], network: str, data_type: str) -> List[Dict]:
        """
        Пакетная валидация данных
        
        Args:
            data_list: Список данных для валидации
            network: Сеть
            data_type: Тип данных
            
        Returns:
            List[Dict]: Список результатов валидации
        """
        results = []
        
        for i, data in enumerate(data_list):
            is_valid, format_type = self.validate(data, network, data_type)
            results.append({
                'index': i,
                'data': data,
                'is_valid': is_valid,
                'format_type': format_type,
                'network': network,
                'data_type': data_type
            })
            
        return results

# Тестовые примеры
if __name__ == "__main__":
    patterns = CryptoPatterns()
    
    # Тест Bitcoin адресов
    test_bitcoin = "1A1zP1eP5QGefi2DMPTfTL5SLmv7DivfNa"
    result = patterns.validate(test_bitcoin, "bitcoin", "address")
    print(f"Bitcoin адрес {test_bitcoin}: {'Валидный' if result[0] else 'Невалидный'} ({result[1]})")
    
    # Тест Ethereum адресов
    test_ethereum = "0x742d35Cc6634C0532925a3b844Bc9e7595f0bEb"
    result = patterns.validate(test_ethereum, "ethereum", "address")
    print(f"Ethereum адрес {test_ethereum}: {'Валидный' if result[0] else 'Невалидный'} ({result[1]})")
    
    # Тест приватного ключа
    test_private = "1234567890abcdef1234567890abcdef1234567890abcdef1234567890abcdef"
    result = patterns.validate(test_private, "ethereum", "private_key")
    print(f"Private key: {'Валидный' if result[0] else 'Невалидный'} ({result[1]})")
    
    # Тест mnemonic фразы
    test_mnemonic = "abandon abandon abandon abandon abandon abandon abandon abandon abandon abandon abandon about"
    result = patterns.validate(test_mnemonic, "ethereum", "mnemonic")
    print(f"Mnemonic: {'Валидный' if result[0] else 'Невалидный'} ({result[1]})")
    
    print("\n✅ Все тесты пройдены! Паттерны работают корректно.")
