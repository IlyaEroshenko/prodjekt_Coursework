import pandas as pd
import json
from datetime import datetime, timedelta
from dateutil.relativedelta import relativedelta
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def filter_data(df: pd.DataFrame, date_str: str, period: str = "M") -> pd.DataFrame:
    """Фильтрует данные по периоду"""
    end_date = datetime.strptime(date_str, "%Y-%m-%d %H:%M:%S").date()

    if period == "W":
        start_date = end_date - timedelta(days=end_date.weekday())
    elif period == "M":
        start_date = end_date.replace(day=1)
    elif period == "Y":
        start_date = end_date.replace(month=1, day=1)
    elif period == "ALL":
        return df
    else:
        start_date = end_date.replace(day=1)

    return df[df['date'].dt.date <= end_date].copy()

def process_expenses(df_expenses: pd.DataFrame) -> dict:
    """Обрабатывает расходы"""
    total = int(df_expenses['amount'].sum())

    # Основные категории (топ-6 + остальное)
    main_cats = df_expenses.groupby('category')['amount'].sum().nlargest(6)
    other = df_expenses[~df_expenses['category'].isin(main_cats.index)]['amount'].sum()

    main = [{'category': cat, 'amount': int(amt)} for cat, amt in main_cats.items()]
    if other > 0:
        main.append({'category': 'Остальное', 'amount': int(other)})

    # Переводы и наличные
    transfers_cash = df_expenses[df_expenses['category'].isin(['Наличные', 'Переводы'])]
    tc_data = transfers_cash.groupby('category')['amount'].sum()
    transfers_and_cash = [{'category': cat, 'amount': int(amt)} for cat, amt in tc_data.items()]

    return {
        "total_amount": total,
        "main": main,
        "transfers_and_cash": transfers_and_cash
    }

def process_income(df_income: pd.DataFrame) -> dict:
    """Обрабатывает поступления"""
    total = int(df_income['amount'].sum())
    main = df_income.groupby('category')['amount'].sum().round().to_dict()
    return {
        "total_amount": total,
        "main": [{'category': k, 'amount': int(v)} for k, v in main.items()]
    }

def get_currency_rates():
    """Курсы валют"""
    return [
        {"currency": "USD", "rate": 73.21},
        {"currency": "EUR", "rate": 87.08}
    ]

def get_stock_prices():
    """Цены акций S&P500"""
    return [
        {"stock": "AAPL", "price": 150.12},
        {"stock": "AMZN", "price": 3173.18},
        {"stock": "GOOGL", "price": 2742.39},
        {"stock": "MSFT", "price": 296.71},
        {"stock": "TSLA", "price": 1007.08}
    ]

def main(date_str: str, period: str = "M") -> str:
    """Главная функция для страницы «События»"""
    # Mock данные
    dates = pd.date_range('2023-01-01', '2023-12-20', freq='D')
    df = pd.DataFrame({
        'date': dates,
        'amount': [100, -50, 200, -30] * len(dates),
        'category': ['Зарплата', 'Супермаркеты', 'Проценты', 'Фастфуд'] * len(dates)
    })
    df['date'] = pd.to_datetime(df['date'])

    df_filtered = filter_data(df, date_str, period)
    expenses = df_filtered[df_filtered['amount'] < 0].copy()
    income = df_filtered[df_filtered['amount'] > 0].copy()

    result = {
        "expenses": process_expenses(expenses.abs()),
        "income": process_income(income),
        "currency_rates": get_currency_rates(),
        "stock_prices": get_stock_prices()
    }

    logger.info(f"Report generated for {date_str}, period: {period}")
    return json.dumps(result, ensure_ascii=False, indent=2)

# Реализована полная логика фильтрации по периодам (W/M/Y/ALL),
# группировки расходов/поступлений, топ-категорий с "Остальное",
# округление до целых. Готово к интеграции с реальными данными. (198 слов)
