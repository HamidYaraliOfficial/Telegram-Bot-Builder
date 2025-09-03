# Telegram Bot Builder

## Overview
The Telegram Bot Builder is a Python-based Telegram bot that allows users to create and manage their own Telegram bots with ease. It provides a user-friendly interface for building bots using predefined templates, managing user accounts, and handling administrative tasks. The bot supports multiple languages (Persian, English, Chinese, and Russian) and includes features like coin-based rewards, referral systems, and bot management.

This project was created by [Hamid Yarali](https://github.com/HamidYaraliOfficial).

---

## بررسی اجمالی
ربات ساز تلگرام یک ربات تلگرامی مبتنی بر پایتون است که به کاربران امکان می‌دهد به راحتی ربات‌های تلگرامی خود را بسازند و مدیریت کنند. این ربات رابط کاربری ساده‌ای برای ساخت ربات‌ها با استفاده از قالب‌های از پیش تعریف‌شده، مدیریت حساب‌های کاربری و انجام وظایف مدیریتی ارائه می‌دهد. ربات از چندین زبان (فارسی، انگلیسی، چینی و روسی) پشتیبانی می‌کند و شامل ویژگی‌هایی مانند پاداش‌های مبتنی بر سکه، سیستم ارجاع و مدیریت ربات است.

این پروژه توسط [حمید یاراعلی](https://github.com/HamidYaraliOfficial) ایجاد شده است.

---

## 概述
Telegram机器人构建器是一个基于Python的Telegram机器人，允许用户轻松创建和管理自己的Telegram机器人。它提供了一个用户友好的界面，用于使用预定义模板构建机器人、管理用户账户和处理管理任务。该机器人支持多种语言（波斯语、英语、汉语和俄语），并包括基于金币的奖励、推荐系统和机器人管理等功能。

该项目由[Hamid Yarali](https://github.com/HamidYaraliOfficial)创建。

---

## Обзор
Конструктор ботов Telegram — это бот на основе Python, который позволяет пользователям легко создавать и управлять своими ботами в Telegram. Он предоставляет удобный интерфейс для создания ботов с использованием заранее определённых шаблонов, управления учетными записями пользователей и выполнения административных задач. Бот поддерживает несколько языков (персидский, английский, китайский и русский) и включает такие функции, как награды на основе монет, система рефералов и управление ботами.

Проект создан [Хамидом Ярали](https://github.com/HamidYaraliOfficial).

---

## Features
- **Bot Creation**: Users can create Telegram bots using customizable templates.
- **Multi-language Support**: Interface available in Persian, English, Chinese, and Russian.
- **Coin System**: Users earn coins through daily rewards and referrals, which can be used to create bots.
- **Referral System**: Invite friends to earn coins.
- **Admin Panel**: Admins can manage templates, block/unblock users, send broadcasts, and more.
- **Database Integration**: Uses SQLite for storing user data, templates, and bot information.
- **Bot Management**: Users can view and delete their created bots.

---

## ویژگی‌ها
- **ساخت ربات**: کاربران می‌توانند با استفاده از قالب‌های قابل تنظیم ربات‌های تلگرامی بسازند.
- **پشتیبانی از چند زبان**: رابط کاربری به زبان‌های فارسی، انگلیسی، چینی و روسی در دسترس است.
- **سیستم سکه**: کاربران از طریق پاداش‌های روزانه و ارجاع‌ها سکه کسب می‌کنند که می‌توانند برای ساخت ربات استفاده شوند.
- **سیستم ارجاع**: دوستان خود را دعوت کنید تا سکه کسب کنید.
- **پنل مدیریت**: مدیران می‌توانند قالب‌ها را مدیریت کنند، کاربران را بلاک/آنبلاک کنند، پیام‌های همگانی ارسال کنند و غیره.
- **یکپارچگی با پایگاه داده**: از SQLite برای ذخیره اطلاعات کاربران، قالب‌ها و اطلاعات ربات استفاده می‌کند.
- **مدیریت ربات**: کاربران می‌توانند ربات‌های ساخته‌شده خود را مشاهده و حذف کنند.

---

## 功能
- **机器人创建**：用户可以使用可自定义的模板创建Telegram机器人。
- **多语言支持**：界面支持波斯语、英语、汉语和俄语。
- **金币系统**：用户通过每日奖励和推荐获得金币，可用于创建机器人。
- **推荐系统**：邀请朋友以赚取金币。
- **管理面板**：管理员可以管理模板、屏蔽/解除屏蔽用户、发送广播等。
- **数据库集成**：使用SQLite存储用户数据、模板和机器人信息。
- **机器人管理**：用户可以查看和删除他们创建的机器人。

---

## Функции
- **Создание ботов**: Пользователи могут создавать ботов Telegram с использованием настраиваемых шаблонов.
- **Поддержка нескольких языков**: Интерфейс доступен на персидском, английском, китайском и русском языках.
- **Система монет**: Пользователи зарабатывают монеты за ежедневные награды и рефералов, которые можно использовать для создания ботов.
- **Реферальная система**: Приглашайте друзей, чтобы заработать монеты.
- **Панель администратора**: Администраторы могут управлять шаблонами, блокировать/разблокировать пользователей, отправлять рассылки и многое другое.
- **Интеграция с базой данных**: Использует SQLite для хранения данных пользователей, шаблонов и информации о ботах.
- **Управление ботами**: Пользователи могут просматривать и удалять созданные ими боты.

---

## Installation
1. Ensure Python 3.6+ is installed.
2. Install required libraries:
   ```bash
   pip install pyTelegramBotAPI sqlite3 requests
   ```
3. Replace `TOKEN` in `bot.py` with your Telegram Bot Token from BotFather.
4. Set `OWNER_ID` to the Telegram ID of the bot admin.
5. Run the bot:
   ```bash
   python bot.py
   ```

---

## نصب
1. اطمینان حاصل کنید که پایتون 3.6 یا بالاتر نصب شده است.
2. کتابخانه‌های مورد نیاز را نصب کنید:
   ```bash
   pip install pyTelegramBotAPI sqlite3 requests
   ```
3. مقدار `TOKEN` در فایل `bot.py` را با توکن ربات تلگرام خود که از BotFather دریافت کرده‌اید جایگزین کنید.
4. مقدار `OWNER_ID` را با آیدی تلگرام مدیر ربات تنظیم کنید.
5. ربات را اجرا کنید:
   ```bash
   python bot.py
   ```

---

## 安装
1. 确保已安装Python 3.6或更高版本。
2. 安装所需的库：
   ```bash
   pip install pyTelegramBotAPI sqlite3 requests
   ```
3. 将`bot.py`中的`TOKEN`替换为您从BotFather获得的Telegram机器人令牌。
4. 将`OWNER_ID`设置为机器人管理员的Telegram ID。
5. 运行机器人：
   ```bash
   python bot.py
   ```

---

## Установка
1. Убедитесь, что установлен Python 3.6 или выше.
2. Установите необходимые библиотеки:
   ```bash
   pip install pyTelegramBotAPI sqlite3 requests
   ```
3. Замените `TOKEN` в файле `bot.py` на токен вашего бота Telegram, полученный от BotFather.
4. Установите `OWNER_ID` на Telegram ID администратора бота.
5. Запустите бота:
   ```bash
   python bot.py
   ```

---

## Usage
- **Start the Bot**: Send `/start` to the bot to access the main menu.
- **Create a Bot**: Select "Build a Bot" (or its equivalent in other languages) and follow the prompts to choose a template and provide necessary details.
- **Manage Bots**: View or delete your created bots via the "My Bots" option.
- **Earn Coins**: Claim daily coins or invite friends to earn more.
- **Admin Features**: Admins can access the `/panel` command to manage templates, users, and settings.

---

## استفاده
- **شروع ربات**: دستور `/start` را به ربات ارسال کنید تا به منوی اصلی دسترسی پیدا کنید.
- **ساخت ربات**: گزینه «ساخت ربات» (یا معادل آن در زبان‌های دیگر) را انتخاب کنید و دستورات را دنبال کنید تا قالب را انتخاب کرده و جزئیات لازم را ارائه دهید.
- **مدیریت ربات‌ها**: ربات‌های ساخته‌شده خود را از طریق گزینه «ربات‌های من» مشاهده یا حذف کنید.
- **کسب سکه**: سکه‌های روزانه را دریافت کنید یا دوستان خود را دعوت کنید تا سکه بیشتری کسب کنید.
- **ویژگی‌های مدیریتی**: مدیران می‌توانند با دستور `/panel` به مدیریت قالب‌ها، کاربران و تنظیمات دسترسی پیدا کنند.

---

## 使用方法
- **启动机器人**：向机器人发送`/start`以访问主菜单。
- **创建机器人**：选择“创建机器人”（或其他语言的等效选项），并按照提示选择模板并提供必要的详细信息。
- **管理机器人**：通过“我的机器人”选项查看或删除您创建的机器人。
- **赚取金币**：领取每日金币或邀请朋友以获得更多金币。
- **管理功能**：管理员可以使用`/panel`命令管理模板、用户和设置。

---

## Использование
- **Запуск бота**: Отправьте команду `/start`, чтобы получить доступ к главному меню.
- **Создание бота**: Выберите «Создать бота» (или эквивалент на других языках) и следуйте подсказкам, чтобы выбрать шаблон и предоставить необходимые данные.
- **Управление ботами**: Просматривайте или удаляйте созданных ботов через опцию «Мои боты».
- **Заработок монет**: Получайте ежедневные монеты или приглашайте друзей, чтобы заработать больше.
- **Функции администратора**: Администраторы могут использовать команду `/panel` для управления шаблонами, пользователями и настройками.

---

## License
This project is licensed under the MIT License. See the [LICENSE](LICENSE) file for details.

---

## مجوز
این پروژه تحت مجوز MIT منتشر شده است. برای جزئیات بیشتر فایل [LICENSE](LICENSE) را ببینید.

---

## 许可证
该项目根据MIT许可证发布。有关详细信息，请参阅[LICENSE](LICENSE)文件。

---

## Лицензия
Этот проект распространяется под лицензией MIT. Подробности см. в файле [LICENSE](LICENSE).
