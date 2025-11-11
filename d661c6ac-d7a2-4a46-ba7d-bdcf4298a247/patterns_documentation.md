# Crypto Patterns Documentation

## 📋 Обзор

Этот документ описывает все паттерны валидации криптовалютных данных, используемые в Crypto Scanner GUI.

## 🔗 Поддерживаемые сети

### 1. Bitcoin (BTC)
- **Legacy адреса**: начинаются с `1`
- **SegWit адреса**: начинаются с `3` 
- **Bech32 адреса**: начинаются с `bc1`
- **Taproot адреса**: начинаются с `bc1p`
- **Приватные ключи**: WIF формат, hex формат
- **Публичные ключи**: сжатые, несжатые, гибридные
- **Мнемонические фразы**: BIP39 (12, 15, 18, 21, 24 слова)

### 2. Ethereum (ETH)
- **Адреса**: начинаются с `0x`, 40 hex символов
- **Приватные ключи**: 64 hex символа, с/без префикса `0x`
- **Публичные ключи**: 128 hex символов, с/без префикса `0x`
- **Мнемонические фразы**: BIP39 стандарт

### 3. Binance Smart Chain (BSC)
- Формат такой же как у Ethereum
- Все адреса совместимы с Ethereum

### 4. Polygon (MATIC)
- Формат такой же как у Ethereum
- Все адреса совместимы с Ethereum

### 5. Fantom (FTM)
- Формат такой же как у Ethereum
- Все адреса совместимы с Ethereum

### 6. Avalanche (AVAX)
- **C-Chain**: формат как у Ethereum (начинается с `0x`)
- **X-Chain**: начинаются с `X-`
- **P-Chain**: начинаются с `P-`
- Приватные/публичные ключи: hex формат

### 7. MoonRiver (MOVR)
- Формат такой же как у Ethereum
- Все адреса совместимы с Ethereum

### 8. MoonBeam (GLMR)
- Формат такой же как у Ethereum
- Все адреса совместимы с Ethereum

### 9. Cronos (CRO)
- Формат такой же как у Ethereum
- Все адреса совместимы с Ethereum

## 🎯 Типы данных и паттерны

### Адреса (Addresses)

#### Bitcoin
```regex
# Legacy (P2PKH)
^1[1-9A-HJ-NP-Za-km-z]{25,34}$

# SegWit (P2SH)
^3[1-9A-HJ-NP-Za-km-z]{25,34}$

# Bech32 (Native SegWit)
^bc1[ac-hj-np-z02-9]{8,87}$

# Taproot
^bc1p[ac-hj-np-z02-9]{8,87}$
```

#### Ethereum и совместимые сети
```regex
# Стандартный формат
^0x[0-9a-fA-F]{40}$

# С чексуммой (дополнительная валидация)
^0x[0-9a-fA-F]{40}$
```

#### Avalanche
```regex
# C-Chain (EVM совместимый)
^0x[0-9a-fA-F]{40}$

# X-Chain
X-[a-z0-9]{1,4}[a-z0-9-]{0,43}$

# P-Chain
P-[a-z0-9]{1,4}[a-z0-9-]{0,43}$
```

### Приватные ключи (Private Keys)

#### Bitcoin
```regex
# WIF (Wallet Import Format)
^[5KL][1-9A-HJ-NP-Za-km-z]{51}$

# WIF Compressed
^[LK][1-9A-HJ-NP-Za-km-z]{51}$

# Hex формат
^[0-9a-fA-F]{64}$
```

#### Ethereum и совместимые сети
```regex
# Hex формат
^[0-9a-fA-F]{64}$

# С префиксом 0x
^0x[0-9a-fA-F]{64}$
```

### Публичные ключи (Public Keys)

#### Bitcoin
```regex
# Сжатый (Compressed)
^02[0-9a-fA-F]{64}$

# Несжатый (Uncompressed)
^04[0-9a-fA-F]{128}$

# Гибридный (Hybrid)
^0[346][0-9a-fA-F]{64}$
```

#### Ethereum и совместимые сети
```regex
# Несжатый
^[0-9a-fA-F]{128}$

# С префиксом 0x
^0x[0-9a-fA-F]{128}$
```

### Мнемонические фразы (Mnemonic Phrases)

Все сети поддерживают BIP39 стандарт:
```regex
# 12 слов
^([a-z]+ ){11}[a-z]+$

# 15 слов
^([a-z]+ ){14}[a-z]+$

# 18 слов
^([a-z]+ ){17}[a-z]+$

# 21 слово
^([a-z]+ ){20}[a-z]+$

# 24 слова
^([a-z]+ ){23}[a-z]+$
```

## 🔍 Примеры валидных данных

### Bitcoin
```
# Адреса
1A1zP1eP5QGefi2DMPTfTL5SLmv7DivfNa          # Legacy
3J98t1WpEZ73CNmQviecrnyiWrnqRhWNLy          # SegWit
bc1qxy2kgdygjrsqtzq2n0yrf2493p83kkfjhx0wlh # Bech32

# Приватные ключи
5JbqJHqKu7bQZtFjXhUzX1vNk8yLpRm3sTgYhWqEiDfXcVbN9z2AbCdEfGhIjK # WIF
L3aT4mKxZcG9rBtqN8JmF3dH7sPqL6vR5yW2nE4uT1oI0aS9dC8fG7hJ6kL5p4 # WIF Compressed
abcdef0123456789abcdef0123456789abcdef0123456789abcdef0123456789 # Hex
```

### Ethereum и совместимые сети
```
# Адреса
0x742d35Cc6634C0532925a3b844Bc9e7595f0bEb
0x89205A3A3b2A69De6Dbf7F01ED13B2108B2c43e7

# Приватные ключи
89205A3A3b2A69De6Dbf7F01ED13B2108B2c43e789205A3A3b2A69De6Dbf7F01ED13B2108B2c43e7
0x89205A3A3b2A69De6Dbf7F01ED13B2108B2c43e789205A3A3b2A69De6Dbf7F01ED13B2108B2c43e7
```

### Мнемонические фразы
```
abandon abandon abandon abandon abandon abandon abandon abandon abandon abandon abandon about
letter advice cage absurd amount doctor acoustic discard ribcart affair cart tennis
```

## ⚙️ Дополнительная валидация

### Ethereum чексумма
Для Ethereum адресов выполняется дополнительная проверка чексуммы по EIP-55:
- Адрес должен соответствовать правилам капитализации символов
- Заглавные символы указывают на биты в хеше адреса

### Bitcoin WIF валидация
Для Bitcoin WIF ключей:
- Проверка контрольной суммы (последние 4 байта)
- Корректность Base58 декодирования

## 🚀 Использование в коде

```python
from crypto_patterns import CryptoPatterns

# Инициализация
patterns = CryptoPatterns()

# Валидация адреса
is_valid, format_type = patterns.validate(
    "0x742d35Cc6634C0532925a3b844Bc9e7595f0bEb", 
    "ethereum", 
    "address"
)

# Автоопределение сети
networks = patterns.auto_detect_network(
    "0x742d35Cc6634C0532925a3b844Bc9e7595f0bEb", 
    "address"
)

# Пакетная валидация
results = patterns.validate_batch(
    data_list, 
    "ethereum", 
    "address"
)
```

## 📝 Примечания

1. **Сетевая совместимость**: Ethereum, BSC, Polygon, Fantom, MoonRiver, MoonBeam, Cronos используют одинаковый формат адресов
2. **Чувствительность к регистру**: Hex адреса нечувствительны к регистру, но Ethereum чексумма требует правильной капитализации
3. **BIP39 слова**: Мнемонические фразы должны использовать слова из официального BIP39 wordlist
4. **Дополнительные проверки**: Некоторые форматы требуют дополнительной валидации (WIF чексумма, Ethereum чексумма)

## 🔧 Обновление паттернов

Для добавления новой сети или изменения существующих паттернов:

1. Отредактируйте `crypto_patterns.py`
2. Добавьте новые паттерны в соответствующий словарь
3. Обновите `regex_patterns.json` если нужно
4. Протестируйте изменения с реальными данными

---

**Версия**: 1.0  
**Последнее обновление**: 2024  
**Совместимость**: Python 3.7+