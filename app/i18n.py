LANGUAGES = ("kk", "ru", "en")
DEFAULT_LANG = "kk"

MESSAGES: dict[str, dict[str, str]] = {
    "nav.events": {"kk": "Іс-шаралар", "ru": "События", "en": "Events"},
    "nav.my": {"kk": "Менің билеттерім", "ru": "Мои билеты", "en": "My tickets"},
    "nav.admin": {"kk": "Әкімші", "ru": "Админ", "en": "Admin"},
    "nav.login": {"kk": "Кіру", "ru": "Войти", "en": "Sign in"},
    "nav.register": {"kk": "Тіркелу", "ru": "Регистрация", "en": "Sign up"},
    "nav.logout": {"kk": "Шығу", "ru": "Выйти", "en": "Sign out"},
    "hero.title": {
        "kk": "Концерт, театр, кино — билетті бір минутта ал",
        "ru": "Концерты, театр, кино — билет за минуту",
        "en": "Concerts, theatre, cinema — tickets in a minute",
    },
    "hero.subtitle": {
        "kk": "Залдан орын таңда, онлайн төле, QR-билетті телефоныңда сақта.",
        "ru": "Выберите место в зале, оплатите онлайн и храните QR-билет в телефоне.",
        "en": "Pick a seat, pay online and keep the QR ticket on your phone.",
    },
    "filter.search": {"kk": "Іздеу...", "ru": "Поиск...", "en": "Search..."},
    "filter.all_cities": {"kk": "Барлық қалалар", "ru": "Все города", "en": "All cities"},
    "filter.all_categories": {"kk": "Барлық санаттар", "ru": "Все категории", "en": "All categories"},
    "filter.apply": {"kk": "Көрсету", "ru": "Показать", "en": "Show"},
    "cat.concert": {"kk": "Концерт", "ru": "Концерт", "en": "Concert"},
    "cat.theatre": {"kk": "Театр", "ru": "Театр", "en": "Theatre"},
    "cat.cinema": {"kk": "Кино", "ru": "Кино", "en": "Cinema"},
    "cat.sport": {"kk": "Спорт", "ru": "Спорт", "en": "Sport"},
    "cat.standup": {"kk": "Стендап", "ru": "Стендап", "en": "Stand-up"},
    "events.empty": {"kk": "Ештеңе табылмады.", "ru": "Ничего не найдено.", "en": "Nothing found."},
    "events.from": {"kk": "бастап", "ru": "от", "en": "from"},
    "events.left": {"kk": "бос орын", "ru": "свободных мест", "en": "seats left"},
    "event.choose": {"kk": "Орын таңдаңыз", "ru": "Выберите места", "en": "Choose seats"},
    "event.stage": {"kk": "САХНА", "ru": "СЦЕНА", "en": "STAGE"},
    "event.free": {"kk": "Бос", "ru": "Свободно", "en": "Free"},
    "event.taken": {"kk": "Бос емес", "ru": "Занято", "en": "Taken"},
    "event.selected": {"kk": "Таңдалған", "ru": "Выбрано", "en": "Selected"},
    "event.vip": {"kk": "VIP", "ru": "VIP", "en": "VIP"},
    "event.row": {"kk": "қатар", "ru": "ряд", "en": "row"},
    "event.seat": {"kk": "орын", "ru": "место", "en": "seat"},
    "event.total": {"kk": "Барлығы", "ru": "Итого", "en": "Total"},
    "event.book": {"kk": "Брондау", "ru": "Забронировать", "en": "Book"},
    "event.login_to_book": {
        "kk": "Брондау үшін жүйеге кіріңіз",
        "ru": "Войдите, чтобы забронировать",
        "en": "Sign in to book",
    },
    "event.max": {
        "kk": "Бір брондауда 6 орынға дейін",
        "ru": "До 6 мест в одной брони",
        "en": "Up to 6 seats per booking",
    },
    "auth.email": {"kk": "Email", "ru": "Email", "en": "Email"},
    "auth.password": {"kk": "Құпиясөз", "ru": "Пароль", "en": "Password"},
    "auth.name": {"kk": "Аты-жөні", "ru": "Имя", "en": "Full name"},
    "auth.login_title": {"kk": "Жүйеге кіру", "ru": "Вход", "en": "Sign in"},
    "auth.register_title": {"kk": "Тіркелу", "ru": "Регистрация", "en": "Create account"},
    "auth.no_account": {"kk": "Аккаунтыңыз жоқ па?", "ru": "Нет аккаунта?", "en": "No account?"},
    "auth.have_account": {"kk": "Аккаунтыңыз бар ма?", "ru": "Уже есть аккаунт?", "en": "Already registered?"},
    "auth.bad_credentials": {
        "kk": "Email немесе құпиясөз қате",
        "ru": "Неверный email или пароль",
        "en": "Wrong email or password",
    },
    "auth.exists": {
        "kk": "Бұл email тіркелген",
        "ru": "Этот email уже зарегистрирован",
        "en": "Email already registered",
    },
    "auth.weak": {
        "kk": "Құпиясөз кемінде 8 таңбадан тұруы керек",
        "ru": "Пароль должен быть не короче 8 символов",
        "en": "Password must be at least 8 characters",
    },
    "checkout.title": {"kk": "Төлем", "ru": "Оплата", "en": "Checkout"},
    "checkout.hold": {
        "kk": "Орындар сіз үшін уақытша сақталды. Қалған уақыт:",
        "ru": "Места временно закреплены за вами. Осталось:",
        "en": "Seats are held for you. Time left:",
    },
    "checkout.demo": {
        "kk": "Демо-режим: нақты ақша алынбайды.",
        "ru": "Демо-режим: деньги не списываются.",
        "en": "Demo mode: no real money is charged.",
    },
    "checkout.pay": {"kk": "Төлеу", "ru": "Оплатить", "en": "Pay"},
    "checkout.cancel": {"kk": "Бас тарту", "ru": "Отменить", "en": "Cancel"},
    "checkout.expired": {
        "kk": "Брондау уақыты өтіп кетті. Орындарды қайта таңдаңыз.",
        "ru": "Время брони истекло. Выберите места заново.",
        "en": "The hold has expired. Please choose seats again.",
    },
    "ticket.title": {"kk": "Сіздің билетіңіз", "ru": "Ваш билет", "en": "Your ticket"},
    "ticket.code": {"kk": "Брондау коды", "ru": "Код брони", "en": "Booking code"},
    "ticket.show": {
        "kk": "Кіре берісте QR-кодты көрсетіңіз",
        "ru": "Покажите QR-код на входе",
        "en": "Show the QR code at the entrance",
    },
    "ticket.price": {"kk": "Бағасы", "ru": "Цена", "en": "Price"},
    "ticket.used": {"kk": "Пайдаланылды", "ru": "Использован", "en": "Used"},
    "my.title": {"kk": "Менің билеттерім", "ru": "Мои билеты", "en": "My tickets"},
    "my.empty": {"kk": "Әзірге билет жоқ.", "ru": "Пока нет билетов.", "en": "No tickets yet."},
    "my.open": {"kk": "Ашу", "ru": "Открыть", "en": "Open"},
    "my.refund": {"kk": "Қайтару", "ru": "Вернуть", "en": "Refund"},
    "status.pending": {"kk": "Төлем күтілуде", "ru": "Ожидает оплаты", "en": "Awaiting payment"},
    "status.paid": {"kk": "Төленді", "ru": "Оплачено", "en": "Paid"},
    "status.cancelled": {"kk": "Бас тартылды", "ru": "Отменено", "en": "Cancelled"},
    "status.refunded": {"kk": "Қайтарылды", "ru": "Возвращено", "en": "Refunded"},
    "assistant.title": {"kk": "Көмекші", "ru": "Помощник", "en": "Assistant"},
    "assistant.placeholder": {"kk": "Сұрағыңызды жазыңыз...", "ru": "Напишите вопрос...", "en": "Ask a question..."},
    "assistant.hello": {
        "kk": "Сәлем! Билет, төлем немесе қайтару туралы сұраңыз.",
        "ru": "Здравствуйте! Спросите о билетах, оплате или возврате.",
        "en": "Hi! Ask me about tickets, payment or refunds.",
    },
    "assistant.ai_note": {
        "kk": "Жауаптарды AI-көмекші береді, қателесуі мүмкін.",
        "ru": "Ответы даёт AI-помощник, он может ошибаться.",
        "en": "Answers come from an AI assistant and may be wrong.",
    },
    "footer.note": {
        "kk": "TicketHub — оқу жобасы. Төлемдер демо-режимде.",
        "ru": "TicketHub — учебный проект. Оплата в демо-режиме.",
        "en": "TicketHub is a study project. Payments are simulated.",
    },
    "error.not_found": {"kk": "Бет табылмады", "ru": "Страница не найдена", "en": "Page not found"},
    "error.seat_taken": {
        "kk": "Таңдалған орындардың бірін біреу алып қойды. Қайта таңдаңыз.",
        "ru": "Одно из мест уже заняли. Выберите заново.",
        "en": "One of the seats was just taken. Please choose again.",
    },
    "error.refund_late": {
        "kk": "Іс-шараға 24 сағаттан аз қалғанда билетті қайтаруға болмайды",
        "ru": "Вернуть билет менее чем за 24 часа до события нельзя",
        "en": "Tickets cannot be refunded less than 24 hours before the event",
    },
    "error.bad_seats": {
        "kk": "Орындар дұрыс таңдалмады",
        "ru": "Места выбраны неверно",
        "en": "Invalid seat selection",
    },
    "admin.title": {"kk": "Басқару панелі", "ru": "Панель управления", "en": "Dashboard"},
    "admin.new_event": {"kk": "Жаңа іс-шара", "ru": "Новое событие", "en": "New event"},
    "admin.checkin": {"kk": "Кіруді тексеру", "ru": "Проверка входа", "en": "Check-in"},
    "admin.save": {"kk": "Сақтау", "ru": "Сохранить", "en": "Save"},
    "admin.revenue": {"kk": "Түсім", "ru": "Выручка", "en": "Revenue"},
    "admin.sold": {"kk": "Сатылды", "ru": "Продано", "en": "Sold"},
    "admin.occupancy": {"kk": "Толымдылық", "ru": "Заполненность", "en": "Occupancy"},
}


def normalize_lang(value: str | None) -> str:
    return value if value in LANGUAGES else DEFAULT_LANG


def translate(key: str, lang: str) -> str:
    entry = MESSAGES.get(key)
    if not entry:
        return key
    return entry.get(lang) or entry[DEFAULT_LANG]
