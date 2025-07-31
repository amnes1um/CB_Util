import requests
import xml.etree.ElementTree as ET
from colorama import init, Fore, Style
import sys

init(autoreset=True)

def print_banner():
    print(Fore.GREEN + Style.BRIGHT + "\n=== Currency Converter (ЦБ РФ) ===\n" + Style.RESET_ALL)

def fetch_rates(url: str = 'https://www.cbr.ru/scripts/XML_daily.asp') -> ET.Element:
    print(Fore.YELLOW + "[INFO]" + Style.RESET_ALL + " Загружаю курсы валют с ЦБ РФ...")
    try:
        resp = requests.get(url, timeout=10)
        resp.encoding = 'windows-1251'
        if resp.status_code == 200:
            print(Fore.GREEN + "[OK]" + Style.RESET_ALL + " Курсы успешно получены.")
            return ET.fromstring(resp.text)
        else:
            print(Fore.RED + "[ERROR]" + Style.RESET_ALL + f" Не удалось получить курсы: HTTP {resp.status_code}")
            sys.exit(1)
    except requests.RequestException as e:
        print(Fore.RED + "[ERROR]" + Style.RESET_ALL + f" Ошибка HTTP запроса: {e}")
        sys.exit(1)

def get_rate(tree: ET.Element, currency: str = 'CNY'):
    for valute in tree.findall('Valute'):
        cc = valute.find('CharCode').text
        if cc.upper() == currency.upper():
            nominal = int(valute.find('Nominal').text)
            value = float(valute.find('Value').text.replace(',', '.'))
            print(Fore.GREEN + "[OK]" + Style.RESET_ALL + f" Найдена валюта: {cc}, курс: {value}, номинал: {nominal}")
            return value, nominal
    print(Fore.RED + "[ERROR]" + Style.RESET_ALL + f" Валюта '{currency}' не найдена.")
    sys.exit(1)

def convert_price(price: float, currency: str = 'CNY') -> float:
    tree = fetch_rates()
    rate, nominal = get_rate(tree, currency)
    return price * rate / nominal

def main():
    print_banner()

    price = None
    currency = None

    if len(sys.argv) > 1:
        try:
            price = float(sys.argv[1])
        except ValueError:
            print(Fore.YELLOW + "[WARN]" + Style.RESET_ALL + " Первый аргумент не число — запрашиваю ввод.")
    if len(sys.argv) > 2:
        c = sys.argv[2].strip().upper()
        if len(c) == 3 and c.isalpha():
            currency = c
        else:
            print(Fore.YELLOW + "[WARN]" + Style.RESET_ALL + " Второй аргумент невалидный, валюту спрошу вручную.")

    while price is None:
        inp = input(Fore.WHITE + "Введите сумму в валюте (например, 100): " + Style.RESET_ALL)
        try:
            price = float(inp)
        except ValueError:
            print(Fore.RED + "Ошибка: введите корректное число." + Style.RESET_ALL)

    while not currency or len(currency) != 3 or not currency.isalpha():
        currency = input(Fore.WHITE + "Введите 3-буквенный код валюты (например, CNY): " + Style.RESET_ALL).upper()

    converted = convert_price(price, currency)
    print()
    print(Fore.GREEN + Style.BRIGHT + f"Результат: {price} {currency} = {converted:.2f} RUB по курсу ЦБ РФ" + Style.RESET_ALL)

if __name__ == "__main__":
    main()
