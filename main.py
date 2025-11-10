"""
TGWeeklyDigest - Telegram Bot для еженедельной статистики чата

Автор: Alexander BotForge
Версия: 1.0.0
Дата: 2025-11-10

Описание:
Бот анализирует активность Telegram-чата за последние 7 дней и формирует отчет
с общей статистикой и топ-5 самых активных участников.

Функции:
- Сбор сообщений за последние 7 дней из указанного чата
- Фильтрация: только обычные сообщения пользователей (не боты, не пересланные)
- Подсчет общего количества сообщений и активных пользователей
- Формирование топ-5 самых активных участников
- Отправка отчета в чат и вывод в консоль
- Логирование всех операций

Changelog:
- v1.0.0 (2025-11-10): Первоначальный релиз
"""

import os
import logging
from datetime import datetime, timedelta
from collections import Counter
from dotenv import load_dotenv
from telethon import TelegramClient
from telethon.tl.types import MessageService, User
import asyncio


# Инициализация логирования
def setup_logging():
    """Настройка системы логирования"""
    if not os.path.exists('logs'):
        os.makedirs('logs')
    
    log_filename = os.path.join('logs', f'digest_{datetime.now().strftime("%Y%m%d_%H%M%S")}.log')
    
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(log_filename, encoding='utf-8'),
            logging.StreamHandler()
        ]
    )
    
    return logging.getLogger(__name__)


# Загрузка конфигурации
def load_config():
    """Загрузка переменных окружения из .env файла"""
    load_dotenv()
    
    required_vars = ['API_ID', 'API_HASH', 'BOT_TOKEN', 'TARGET_CHAT_ID']
    config = {}
    
    for var in required_vars:
        value = os.getenv(var)
        if not value:
            raise ValueError(f"Переменная окружения {var} не найдена в .env файле")
        config[var] = value
    
    # Конвертируем API_ID в int, TARGET_CHAT_ID может быть int или str
    try:
        config['API_ID'] = int(config['API_ID'])
        # Пробуем конвертировать TARGET_CHAT_ID в int, если это возможно
        try:
            config['TARGET_CHAT_ID'] = int(config['TARGET_CHAT_ID'])
        except ValueError:
            # Если не получается, оставляем как строку (для username)
            pass
    except ValueError as e:
        raise ValueError(f"Ошибка конвертации API_ID: {e}")
    
    return config


# Функция для проверки, является ли пользователь ботом
def is_bot(user):
    """Проверка, является ли пользователь ботом"""
    if not isinstance(user, User):
        return False
    return user.bot


# Функция для фильтрации сообщений
def is_valid_message(message):
    """
    Проверка, подходит ли сообщение для статистики
    
    Критерии:
    - Не сервисное сообщение
    - Не пересланное
    - Не ответ (reply)
    - Не от бота
    """
    # Исключаем сервисные сообщения
    if isinstance(message, MessageService):
        return False
    
    # Исключаем пересланные сообщения
    if message.fwd_from is not None:
        return False
    
    # Исключаем реплаи
    if message.reply_to is not None:
        return False
    
    # Исключаем сообщения от ботов
    if message.sender and is_bot(message.sender):
        return False
    
    # Проверяем наличие отправителя
    if not message.sender_id:
        return False
    
    return True


# Функция для получения отображаемого имени пользователя
def get_user_display_name(user):
    """Получение отображаемого имени пользователя"""
    if not user:
        return "Unknown"
    
    # Если есть username, используем его
    if user.username:
        return f"@{user.username}"
    
    # Иначе используем имя и фамилию
    name_parts = []
    if user.first_name:
        name_parts.append(user.first_name)
    if user.last_name:
        name_parts.append(user.last_name)
    
    return " ".join(name_parts) if name_parts else f"User_{user.id}"


# Функция сбора статистики
async def collect_statistics(client, chat_id, days=7):
    """
    Сбор статистики за указанное количество дней
    
    Args:
        client: TelegramClient
        chat_id: ID или username чата
        days: количество дней для анализа (по умолчанию 7)
    
    Returns:
        dict: Словарь со статистикой
    """
    logger = logging.getLogger(__name__)
    
    # Определяем временной интервал
    end_date = datetime.now()
    start_date = end_date - timedelta(days=days)
    
    logger.info(f"Анализ периода: {start_date.strftime('%Y-%m-%d %H:%M:%S')} - {end_date.strftime('%Y-%m-%d %H:%M:%S')}")
    
    # Счетчики
    message_count = 0
    user_messages = Counter()
    active_users = set()
    user_objects = {}  # Для хранения объектов пользователей
    
    try:
        # Получаем сообщения за указанный период
        async for message in client.iter_messages(chat_id, offset_date=end_date, reverse=False):
            # Проверяем, что сообщение в нужном временном диапазоне
            if message.date < start_date:
                continue
            
            # Применяем фильтрацию
            if not is_valid_message(message):
                continue
            
            # Получаем информацию об отправителе
            sender = await message.get_sender()
            if not sender:
                continue
            
            # Сохраняем объект пользователя
            if sender.id not in user_objects:
                user_objects[sender.id] = sender
            
            # Увеличиваем счетчики
            message_count += 1
            user_messages[sender.id] += 1
            active_users.add(sender.id)
        
        logger.info(f"Обработано сообщений: {message_count}")
        logger.info(f"Активных пользователей: {len(active_users)}")
        
        # Формируем топ-5
        top_users = []
        for user_id, msg_count in user_messages.most_common(5):
            user = user_objects.get(user_id)
            display_name = get_user_display_name(user)
            top_users.append({
                'user_id': user_id,
                'display_name': display_name,
                'message_count': msg_count
            })
        
        logger.info(f"Топ-5 пользователей: {[(u['display_name'], u['message_count']) for u in top_users]}")
        
        return {
            'start_date': start_date,
            'end_date': end_date,
            'total_messages': message_count,
            'active_users': len(active_users),
            'top_users': top_users
        }
    
    except Exception as e:
        logger.error(f"Ошибка при сборе статистики: {e}")
        raise


# Функция формирования отчета
def format_report(stats):
    """
    Формирование текстового отчета
    
    Args:
        stats: словарь со статистикой
    
    Returns:
        str: отформатированный отчет
    """
    start_date = stats['start_date']
    end_date = stats['end_date']
    
    # Формируем заголовок с датами
    date_range = f"{start_date.strftime('%d')}–{end_date.strftime('%d %b')}"
    
    report_lines = [
        f"📊 Weekly Chat Report ({date_range})",
        "",
        f"📨 Total messages: {stats['total_messages']}",
        f"👥 Active users: {stats['active_users']}",
        ""
    ]
    
    # Добавляем топ-5
    if stats['top_users']:
        report_lines.append("🏆 Top 5 Most Active Users:")
        for i, user in enumerate(stats['top_users'], 1):
            report_lines.append(f"{i}. {user['display_name']} — {user['message_count']} messages")
    else:
        report_lines.append("No active users in this period.")
    
    return "\n".join(report_lines)


# Функция отправки отчета
async def send_report(client, chat_id, report_text):
    """
    Отправка отчета в чат
    
    Args:
        client: TelegramClient
        chat_id: ID или username чата
        report_text: текст отчета
    """
    logger = logging.getLogger(__name__)
    
    try:
        await client.send_message(chat_id, report_text)
        logger.info("Отчет успешно отправлен в чат")
    except Exception as e:
        logger.error(f"Ошибка при отправке отчета: {e}")
        raise


# Главная функция
async def main():
    """Главная функция выполнения бота"""
    logger = setup_logging()
    logger.info("=" * 60)
    logger.info("TGWeeklyDigest - запуск бота")
    logger.info("=" * 60)
    
    try:
        # Загрузка конфигурации
        logger.info("Загрузка конфигурации...")
        config = load_config()
        logger.info("Конфигурация загружена успешно")
        
        # Создание клиента
        logger.info("Подключение к Telegram...")
        client = TelegramClient('digest_session', config['API_ID'], config['API_HASH'])
        
        await client.start(bot_token=config['BOT_TOKEN'])
        logger.info("Успешное подключение к Telegram")
        
        # Сбор статистики
        logger.info(f"Начало сбора статистики для чата: {config['TARGET_CHAT_ID']}")
        stats = await collect_statistics(client, config['TARGET_CHAT_ID'])
        
        # Формирование отчета
        logger.info("Формирование отчета...")
        report_text = format_report(stats)
        
        # Вывод в консоль
        print("\n" + "=" * 60)
        print("ОТЧЕТ:")
        print("=" * 60)
        print(report_text)
        print("=" * 60 + "\n")
        
        # Отправка отчета в чат
        logger.info("Отправка отчета в чат...")
        await send_report(client, config['TARGET_CHAT_ID'], report_text)
        
        logger.info("=" * 60)
        logger.info("Работа бота завершена успешно")
        logger.info("=" * 60)
        
    except ValueError as e:
        logger.error(f"Ошибка конфигурации: {e}")
        print(f"\n❌ Ошибка конфигурации: {e}")
        print("Проверьте файл .env и убедитесь, что все переменные заполнены корректно.")
        
    except Exception as e:
        logger.error(f"Критическая ошибка: {e}", exc_info=True)
        print(f"\n❌ Критическая ошибка: {e}")
        print("Подробности в файле логов.")
        
    finally:
        if 'client' in locals():
            await client.disconnect()
            logger.info("Отключение от Telegram")


# Точка входа
if __name__ == "__main__":
    asyncio.run(main())
