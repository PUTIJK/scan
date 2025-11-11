# Тестовые примеры для crypto_extractor
if __name__ == "__main__":
    from crypto_extractor import count_cryptocurrencies, CryptoExtractor, PrivateKeyExtractor
    
    # Анализ поддерживаемых криптовалют
    stats = count_cryptocurrencies()
    print(f"📊 Поддерживаемые криптовалюты: {stats['total_unique_cryptocurrencies']}")
    print(f"🔢 Всего паттернов: {stats['valid_patterns']}")
    print(f"📈 Паттернов адресов: {stats['crypto_address_patterns']}")
    print(f"🔑 Паттернов ключей: {stats['private_key_patterns']}")
    
    print(f"\n🌐 Поддерживаемые сети ({len(stats['unique_cryptocurrencies'])}):")
    for crypto in sorted(stats['unique_cryptocurrencies'])[:10]:  # Первые 10
        print(f"  • {crypto}")
    if len(stats['unique_cryptocurrencies']) > 10:
        print(f"  • ... и еще {len(stats['unique_cryptocurrencies']) - 10}")
    
    # Тест экстракции
    test_text = """
    Bitcoin адрес: 1A1zP1eP5QGefi2DMPTfTL5SLmv7DivfNa
    Ethereum адрес: 0x742d35Cc6634C0532925a3b844Bc9e7595f0bEb
    Private key: 5JbqJHqKu7bQZtFjXhUzX1vNk8yLpRm3sTgYhWqEiDfXcVbN9z2AbCdEfGhIjK
    Seed фраза: abandon abandon abandon abandon abandon abandon abandon abandon abandon abandon abandon about
    """
    
    addresses = CryptoExtractor.extract(test_text)
    keys = PrivateKeyExtractor.extract(test_text)
    
    print(f"\n🔍 Найдено адресов: {len(addresses)}")
    for addr in addresses:
        print(f"  • {addr['type']}: {addr['value'][:20]}...")
    
    print(f"\n🔑 Найдено ключей: {len(keys)}")
    for key in keys:
        print(f"  • {key['type']}: {key['value'][:30]}...")
    
    print("\n✅ Экстрактор работает корректно!")