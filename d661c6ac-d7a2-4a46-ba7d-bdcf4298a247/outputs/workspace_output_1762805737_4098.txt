import re

class CryptoExtractor:
    """Экстрактор криптовалютных адресов и seed-фраз с максимальным покрытием"""
    
    PATTERNS = {
        # Bitcoin и форки
        "Bitcoin (BTC) P2PKH": r"\b[13][a-km-zA-HJ-NP-Z1-9]{25,34}\b",
        "Bitcoin (BTC) P2SH": r"\b3[a-km-zA-HJ-NP-Z1-9]{25,34}\b",
        "Bitcoin (BTC) Bech32": r"\bbc1[a-z0-9]{39,59}\b",
        "Bitcoin Cash (BCH)": r"\b[13][a-km-zA-HJ-NP-Z1-9]{25,34}\b|bitcoincash:[qpzry9x8gf2tvdw0s3jn54khce6mua7l]{42}",
        "Bitcoin SV (BSV)": r"\b[13][a-km-zA-HJ-NP-Z1-9]{25,34}\b",
        "Litecoin (LTC) Legacy": r"\b[LM][a-km-zA-HJ-NP-Z1-9]{26,33}\b",
        "Litecoin (LTC) Bech32": r"\bltc1[a-z0-9]{39,59}\b",
        "Dogecoin (DOGE)": r"\bD[5-9A-HJ-NP-U][1-9A-HJ-NP-Za-km-z]{32}\b",
        
        # Ethereum и EVM-совместимые
        "Ethereum (ETH)": r"\b0x[a-fA-F0-9]{40}\b",
        "Ethereum Classic (ETC)": r"\b0x[a-fA-F0-9]{40}\b",
        "Polygon (MATIC)": r"\b0x[a-fA-F0-9]{40}\b",
        "Binance Smart Chain (BSC)": r"\b0x[a-fA-F0-9]{40}\b",
        "Avalanche C-Chain": r"\b0x[a-fA-F0-9]{40}\b",
        "Arbitrum": r"\b0x[a-fA-F0-9]{40}\b",
        "Optimism": r"\b0x[a-fA-F0-9]{40}\b",
        "Fantom (FTM)": r"\b0x[a-fA-F0-9]{40}\b",
        
        # Другие Layer 1
        "Solana (SOL)": r"\b[1-9A-HJ-NP-Za-km-z]{32,44}\b",
        "Tron (TRX)": r"\bT[A-Za-z1-9]{33}\b",
        "Ripple (XRP)": r"\br[a-zA-Z0-9]{24,34}\b",
        "Cardano (ADA) Shelley": r"\baddr1[a-z0-9]{58,103}\b",
        "Cardano (ADA) Byron": r"\bDdzFF[a-zA-Z0-9]{94}\b",
        "Polkadot (DOT)": r"\b1[0-9a-zA-Z]{47}\b",
        "Kusama (KSM)": r"\b[A-HJ-NP-Za-km-z]{47,48}\b",
        "Monero (XMR)": r"\b4[0-9AB][1-9A-HJ-NP-Za-km-z]{93}\b",
        "Zcash (ZEC) Transparent": r"\bt1[a-zA-Z0-9]{33}\b",
        "Zcash (ZEC) Shielded": r"\bzs1[a-z0-9]{75}\b",
        
        # Binance и производные
        "Binance Chain (BNB)": r"\bbnb1[qpzry9x8gf2tvdw0s3jn54khce6mua7l]{38}\b",
        
        # Avalanche
        "Avalanche X-Chain": r"\bX-avax1[qpzry9x8gf2tvdw0s3jn54khce6mua7l]{38}\b",
        "Avalanche P-Chain": r"\bP-avax1[qpzry9x8gf2tvdw0s3jn54khce6mua7l]{38}\b",
        
        # Cosmos экосистема
        "Cosmos (ATOM)": r"\bcosmos1[qpzry9x8gf2tvdw0s3jn54khce6mua7l]{38}\b",
        "Terra (LUNA)": r"\bterra1[qpzry9x8gf2tvdw0s3jn54khce6mua7l]{38}\b",
        "Osmosis (OSMO)": r"\bosmo1[qpzry9x8gf2tvdw0s3jn54khce6mua7l]{38}\b",
        
        # Другие популярные
        "Stellar (XLM)": r"\bG[A-Z2-7]{55}\b",
        "Algorand (ALGO)": r"\b[A-Z2-7]{58}\b",
        "VeChain (VET)": r"\b0x[a-fA-F0-9]{40}\b",
        "Hedera (HBAR)": r"\b0\.0\.[0-9]{1,7}\b",
        "NEAR Protocol": r"\b[a-z0-9_-]{2,64}\.near\b",
        "Elrond (EGLD)": r"\berd1[qpzry9x8gf2tvdw0s3jn54khce6mua7l]{58}\b",
        "Aptos (APT)": r"\b0x[a-fA-F0-9]{64}\b",
        "Sui": r"\b0x[a-fA-F0-9]{64}\b",
        "Ton": r"\b[EU][Qf][a-zA-Z0-9_-]{46}\b",
        
        # Filecoin
        "Filecoin (FIL)": r"\bf[0-9][a-z0-9]{38,85}\b",
        
        # Nano
        "Nano (XNO)": r"\bnano_[13][13-9a-km-uw-z]{59}\b",
        
        # IOTA
        "IOTA": r"\biota1[qpzry9x8gf2tvdw0s3jn54khce6mua7l]{59}\b",
        
        # Dash
        "Dash (DASH)": r"\bX[1-9A-HJ-NP-Za-km-z]{33}\b",
        
        # Neo
        "Neo (NEO)": r"\bA[0-9a-zA-Z]{33}\b",
        
        # Tezos
        "Tezos (XTZ)": r"\btz1[1-9A-HJ-NP-Za-km-z]{33}\b",
        
        # Waves
        "Waves": r"\b3P[1-9A-HJ-NP-Za-km-z]{33}\b",
        
        # Seed-фразы (12, 15, 18, 21, 24 слова)
        "Seed-фраза 12 слов (BIP39)": r"\b(?:[a-z]{3,8}\s+){11}[a-z]{3,8}\b",
        "Seed-фраза 15 слов (BIP39)": r"\b(?:[a-z]{3,8}\s+){14}[a-z]{3,8}\b",
        "Seed-фраза 18 слов (BIP39)": r"\b(?:[a-z]{3,8}\s+){17}[a-z]{3,8}\b",
        "Seed-фраза 21 слово (BIP39)": r"\b(?:[a-z]{3,8}\s+){20}[a-z]{3,8}\b",
        "Seed-фраза 24 слова (BIP39)": r"\b(?:[a-z]{3,8}\s+){23}[a-z]{3,8}\b",
        
        # Упоминания криптовалют
        "Упоминания криптовалют": r"\b(bitcoin|btc|ethereum|eth|bnb|usdt|usdc|tether|busd|dai|tron|trx|monero|xmr|solana|sol|dogecoin|doge|shib|shiba|litecoin|ltc|ripple|xrp|cardano|ada|polkadot|dot|avalanche|avax|chainlink|link|uniswap|uni|polygon|matic|stellar|xlm|cosmos|atom|algorand|algo|vechain|vet|filecoin|fil|hedera|hbar|near|elrond|egld|fantom|ftm|aptos|apt|optimism|op|arbitrum|arb|wallet|кошелек|seed|mnemonic|мнемоника|private[\s_-]?key|приватный[\s_-]?ключ)\b",
        
        # Ключевые слова в контексте криптовалют
        "Контекст: баланс": r"\b(balance|баланс|holdings|amount|сумма)[\s:]+[0-9.]+\s*(btc|eth|usdt|bnb|sol|ada|dot|xrp|ltc|doge|trx|matic|avax|atom|link|uni|xlm|algo|vet|fil|hbar|near|ftm|apt|op|arb)\b",
        "Контекст: транзакция": r"\b(transaction|транзакция|tx|txid|txhash|hash)[\s:]+[0-9a-fA-F]{64}\b",
        "Контекст: адрес": r"\b(address|адрес|wallet|кошелек)[\s:]+([13]|0x|bc1|bnb1|cosmos1|terra1)[a-zA-Z0-9]{25,}\b",
    }
    
    @classmethod
    def extract(cls, content):
        """Извлечение криптовалютных данных из текста"""
        results = []
        seen = set()  # Для избежания дубликатов
        
        for name, pattern in cls.PATTERNS.items():
            try:
                # Включаем re.IGNORECASE для поиска без учета регистра, что важно для упоминаний и контекста
                matches = re.finditer(pattern, content, re.IGNORECASE | re.MULTILINE)
                for match in matches:
                    value = match.group(0).strip()
                    
                    # Пропускаем слишком короткие совпадения
                    is_short_match = len(value) < 8
                    is_specific_type = any(key in name for key in ['Seed', 'Упоминания', 'Контекст'])
                    
                    if is_short_match and not is_specific_type:
                        continue
                    
                    # Определяем категорию
                    if 'Seed' in name or 'мнемоник' in name.lower():
                        category = 'Seed-фразы'
                    elif 'Упоминания' in name or 'Контекст' in name:
                        category = 'Упоминания криптовалют'
                    else:
                        category = 'Криптовалютные адреса'
                    
                    # Создаем уникальный ключ для проверки дубликатов
                    unique_key = f"{name}:{value}"
                    if unique_key not in seen:
                        seen.add(unique_key)
                        results.append({
                            'type': name,
                            'value': value,
                            'category': category
                        })
            except Exception as e:
                # Игнорируем ошибки regex для отдельных паттернов
                continue
        
        return results


class PrivateKeyExtractor:
    """Экстрактор приватных ключей всех форматов с максимальным покрытием"""
    
    PATTERNS = {
        # PEM форматы
        "RSA Private Key (PEM)": r"-----BEGIN\s+RSA\s+PRIVATE\s+KEY-----[\s\S]{100,}?-----END\s+RSA\s+PRIVATE\s+KEY-----",
        "Private Key (PKCS#8 PEM)": r"-----BEGIN\s+PRIVATE\s+KEY-----[\s\S]{100,}?-----END\s+PRIVATE\s+KEY-----",
        "Encrypted Private Key (PEM)": r"-----BEGIN\s+ENCRYPTED\s+PRIVATE\s+KEY-----[\s\S]{100,}?-----END\s+ENCRYPTED\s+PRIVATE\s+KEY-----",
        "EC Private Key (PEM)": r"-----BEGIN\s+EC\s+PRIVATE\s+KEY-----[\s\S]{100,}?-----END\s+EC\s+PRIVATE\s+KEY-----",
        "DSA Private Key (PEM)": r"-----BEGIN\s+DSA\s+PRIVATE\s+KEY-----[\s\S]{100,}?-----END\s+DSA\s+PRIVATE\s+KEY-----",
        
        # SSH ключи
        "OpenSSH Private Key": r"-----BEGIN\s+OPENSSH\s+PRIVATE\s+KEY-----[\s\S]{100,}?-----END\s+OPENSSH\s+PRIVATE\s+KEY-----",
        
        # PGP/GPG ключи
        "PGP Private Key Block": r"-----BEGIN\s+PGP\s+PRIVATE\s+KEY\s+BLOCK-----[\s\S]{100,}?-----END\s+PGP\s+PRIVATE\s+KEY\s+BLOCK-----",
        
        # Крипто форматы - Bitcoin и производные
        "WIF Private Key (Bitcoin compressed)": r"\b[KL][1-9A-HJ-NP-Za-km-z]{51}\b",
        "WIF Private Key (Bitcoin uncompressed)": r"\b5[1-9A-HJ-NP-Za-km-z]{50}\b",
        
        # Ethereum и EVM
        "Ethereum Private Key (hex 64)": r"\b(?:0x)?[a-fA-F0-9]{64}\b",
        "Ethereum Private Key (hex 66 с 0x)": r"\b0x[a-fA-F0-9]{64}\b",
        
        # Solana
        "Solana Private Key (Base58)": r"\b[1-9A-HJ-NP-Za-km-z]{87,88}\b",
        
        # BIP39 Mnemonic (seed фразы)
        "BIP39 Mnemonic 12 слов": r"\b(?:[a-z]{3,8}\s+){11}[a-z]{3,8}\b",
        "BIP39 Mnemonic 15 слов": r"\b(?:[a-z]{3,8}\s+){14}[a-z]{3,8}\b",
        "BIP39 Mnemonic 18 слов": r"\b(?:[a-z]{3,8}\s+){17}[a-z]{3,8}\b",
        "BIP39 Mnemonic 21 словo": r"\b(?:[a-z]{3,8}\s+){20}[a-z]{3,8}\b",
        "BIP39 Mnemonic 24 слова": r"\b(?:[a-z]{3,8}\s+){23}[a-z]{3,8}\b",
        
        # Base64 encoded keys
        "Private Key Base64 (256 bit)": r"\b[A-Za-z0-9+/]{43}=\b",
        "Private Key Base64 (512 bit)": r"\b[A-Za-z0-9+/]{86}==\b",
        "Private Key Base64 (длинный)": r"\b[A-Za-z0-9+/]{100,}={0,2}\b",
        
        # Hex форматы разной длины
        "Private Key Hex 32 bytes (256 bit)": r"\b[a-fA-F0-9]{64}\b",
        "Private Key Hex 64 bytes (512 bit)": r"\b[a-fA-F0-9]{128}\b",
        
        # PKCS форматы
        "PKCS#1 Private Key": r"-----BEGIN\s+RSA\s+PRIVATE\s+KEY-----[\s\S]{100,}?-----END\s+RSA\s+PRIVATE\s+KEY-----",
        "PKCS#8 Private Key": r"-----BEGIN\s+PRIVATE\s+KEY-----[\s\S]{100,}?-----END\s+PRIVATE\s+KEY-----",
        
        # JWT и другие токены с приватными ключами
        "JSON Web Key (JWK) Private": r'["\']kty["\']\s*:\s*["\'](?:RSA|EC|OKP)["\'][\s\S]{50,500}["\']d["\']\s*:\s*["\'][A-Za-z0-9_-]+["\']',
        
        # Ключевые слова в контексте
        "Контекст: private key": r"(?:private[\s_-]?key|secret[\s_-]?key|priv|секретный[\s_-]?ключ|приватный[\s_-]?ключ)[\s:=]+['&quot;]?([a-fA-F0-9]{64}|[A-Za-z0-9+/]{40,}={0,2}|[1-9A-HJ-NP-Za-km-z]{50,})['&quot;]?",
        "Контекст: seed/mnemonic": r"(?:seed|mnemonic|мнемоник|сид|фраза)[\s:=]+['&quot;]?([a-z]{3,8}(?:\s+[a-z]{3,8}){11,23})['&quot;]?",
        
        # Wallet форматы
        "Keystore JSON (Ethereum)": r'\{[\s\S]*?"crypto"[\s\S]*?"ciphertext"[\s\S]*?"kdf"[\s\S]*?\}',
        
        # Litecoin
        "Litecoin WIF Private Key": r"\b[6T][1-9A-HJ-NP-Za-km-z]{50,51}\b",
        
        # Dogecoin
        "Dogecoin WIF Private Key": r"\b[69Q][1-9A-HJ-NP-Za-km-z]{50,51}\b",
        
        # Monero
        "Monero Private Spend Key": r"\b[a-fA-F0-9]{64}\b",
        
        # Cardano
        "Cardano Private Key": r"\b[a-fA-F0-9]{128}\b",
        
        # Polkadot/Substrate
        "Polkadot Seed Phrase": r"\b(?:[a-z]{3,8}\s+){11,23}[a-z]{3,8}\b",
        
        # Zcash
        "Zcash Private Key": r"\bsecret-extended-key-main[0-9a-z]{270,}\b",
        
        # Tron
        "Tron Private Key (hex)": r"\b[a-fA-F0-9]{64}\b",
        
        # Ripple
        "Ripple Secret Key": r"\bs[a-zA-Z0-9]{28}\b",
        
        # Stellar
        "Stellar Secret Seed": r"\bS[A-Z2-7]{55}\b",
        
        # Near
        "NEAR Private Key": r"\bed25519:[1-9A-HJ-NP-Za-km-z]{43,44}\b",
        
        # Aptos/Sui
        "Aptos/Sui Private Key (hex)": r"\b(?:0x)?[a-fA-F0-9]{64}\b",
    }
    
    @classmethod
    def extract(cls, content):
        """Извлечение приватных ключей из текста"""
        results = []
        seen = set()  # Для избежания дубликатов
        
        for name, pattern in cls.PATTERNS.items():
            try:
                # Добавлен re.DOTALL для корректного захвата многострочных PEM/SSH ключей
                matches = re.finditer(pattern, content, re.IGNORECASE | re.MULTILINE | re.DOTALL)
                for match in matches:
                    # Берем полное совпадение или первую группу, если она есть
                    value = match.group(1) if match.groups() and len(match.groups()) >= 1 else match.group(0)
                    value = value.strip()
                    
                    # Пропускаем слишком короткие совпадения
                    if len(value) < 20 and 'Контекст' not in name and 'BIP39' not in name:
                        continue
                    
                    # Определяем категорию
                    if 'PEM' in name or 'OpenSSH' in name or 'PGP' in name or 'PKCS' in name:
                        category = 'Сертификат/SSH ключи'
                    elif 'Mnemonic' in name or 'BIP39' in name or 'Seed' in name or 'мнемоник' in name.lower() or 'сид' in name.lower():
                        category = 'Seed-фразы (Mnemonic)'
                    elif 'Keystore' in name or 'JSON' in name:
                        category = 'Wallet файлы'
                    else:
                        category = 'Приватные ключи'
                    
                    # Создаем уникальный ключ для проверки дубликатов
                    unique_key = f"{name}:{value[:50]}"  # Используем первые 50 символов для длинных ключей
                    if unique_key not in seen:
                        seen.add(unique_key)
                        results.append({
                            'type': name,
                            'value': value,
                            'category': category
                        })
            except Exception as e:
                # Игнорируем ошибки regex для отдельных паттернов
                continue
        
        return results


def count_cryptocurrencies():
    """Подсчет количества поддерживаемых криптовалют"""
    
    # Подсчет уникальных криптовалют из CryptoExtractor
    crypto_patterns = CryptoExtractor.PATTERNS
    crypto_count = 0
    crypto_coins = set()
    
    for pattern_name in crypto_patterns.keys():
        if '🚫 ЗАПРЕЩЕНО' not in pattern_name and 'Упоминания' not in pattern_name and 'Контекст' not in pattern_name and 'Seed' not in pattern_name:
            # Извлекаем тикер из названия
            if '(' in pattern_name and ')' in pattern_name:
                ticker = pattern_name.split('(')[1].split(')')[0]
                crypto_coins.add(ticker)
            elif ':' in pattern_name:
                ticker = pattern_name.split(':')[0].strip()
                crypto_coins.add(ticker)
            else:
                # Берем первое слово
                ticker = pattern_name.split()[0]
                crypto_coins.add(ticker)
    
    # Подсчет уникальных сетей из PrivateKeyExtractor
    private_patterns = PrivateKeyExtractor.PATTERNS
    private_coins = set()
    
    for pattern_name in private_patterns.keys():
        if '🚫 ЗАПРЕЩЕНО' not in pattern_name and 'Контекст' not in pattern_name:
            # Извлекаем название криптовалюты
            if 'Bitcoin' in pattern_name:
                private_coins.add('BTC')
            elif 'Ethereum' in pattern_name:
                private_coins.add('ETH')
            elif 'Solana' in pattern_name:
                private_coins.add('SOL')
            elif 'Litecoin' in pattern_name:
                private_coins.add('LTC')
            elif 'Dogecoin' in pattern_name:
                private_coins.add('DOGE')
            elif 'Monero' in pattern_name:
                private_coins.add('XMR')
            elif 'Cardano' in pattern_name:
                private_coins.add('ADA')
            elif 'Polkadot' in pattern_name:
                private_coins.add('DOT')
            elif 'Zcash' in pattern_name:
                private_coins.add('ZEC')
            elif 'Tron' in pattern_name:
                private_coins.add('TRX')
            elif 'Ripple' in pattern_name:
                private_coins.add('XRP')
            elif 'Stellar' in pattern_name:
                private_coins.add('XLM')
            elif 'NEAR' in pattern_name:
                private_coins.add('NEAR')
            elif 'Aptos' in pattern_name:
                private_coins.add('APT')
            elif 'Sui' in pattern_name:
                private_coins.add('SUI')
    
    # Объединяем все уникальные криптовалюты
    all_coins = crypto_coins.union(private_coins)
    
    # Добавляем общие категории
    categories = {
        'EVM-совместимые сети': ['ETH', 'ETC', 'BSC', 'MATIC', 'FTM', 'AVAX', 'ARB', 'OP'],
        'Bitcoin-форки': ['BTC', 'BCH', 'BSV', 'LTC', 'DOGE', 'DASH'],
        'Cosmos экосистема': ['ATOM', 'LUNA', 'OSMO', 'JUNO', 'OSMO'],
        'Stellar форки': ['XLM'],
        'Полностью отдельные': ['SOL', 'TRX', 'XRP', 'ADA', 'DOT', 'KSM', 'XMR', 'ZEC', 'NEAR', 'EGLD', 'APT', 'SUI', 'TON', 'FIL', 'XNO', 'IOTA', 'NEO', 'XTZ', 'WAVES', 'HBAR', 'VET']
    }
    
    total_patterns = len(crypto_patterns) + len(private_patterns)
    valid_patterns = len([p for p in crypto_patterns.keys() if '🚫 ЗАПРЕЩЕНО' not in p]) + \
                    len([p for p in private_patterns.keys() if '🚫 ЗАПРЕЩЕНО' not in p])
    
    return {
        'total_unique_cryptocurrencies': len(all_coins),
        'unique_cryptocurrencies': sorted(list(all_coins)),
        'total_patterns': total_patterns,
        'valid_patterns': valid_patterns,
        'crypto_address_patterns': len([p for p in crypto_patterns.keys() if '🚫 ЗАПРЕЩЕНО' not in p]),
        'private_key_patterns': len([p for p in private_patterns.keys() if '🚫 ЗАПРЕЩЕНО' not in p]),
        'categories': categories,
        'pattern_breakdown': {
            'Bitcoin и форки': len([p for p in crypto_patterns.keys() if 'Bitcoin' in p or 'Litecoin' in p or 'Dogecoin' in p or 'Dash' in p]),
            'Ethereum и EVM': len([p for p in crypto_patterns.keys() if any(net in p for net in ['Ethereum', 'BSC', 'Polygon', 'Fantom', 'Avalanche', 'Arbitrum', 'Optimism'])]),
            'Другие L1': len([p for p in crypto_patterns.keys() if any(net in p for net in ['Solana', 'Tron', 'Ripple', 'Cardano', 'Polkadot', 'Monero', 'Zcash'])]),
            'Cosmos экосистема': len([p for p in crypto_patterns.keys() if any(net in p for net in ['Cosmos', 'Terra', 'Osmosis'])]),
            'Прочие сети': len([p for p in crypto_patterns.keys() if any(net in p for net in ['Stellar', 'Algorand', 'NEAR', 'Elrond', 'Filecoin', 'Ton'])])
        }
    }


    return result


if __name__ == "__main__":
    pass