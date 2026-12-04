/* Сгенерировано из bot/config.json и bot/faq.json: python -m dopamine_bot.sync_public. Не править руками. */
window.DOPA = {
 "config": {
  "_comment": "Данные студии для бота, эмуляторов и сайта. Цены, длительность, список процедур и интервалы курса ниже - ПРИМЕРНЫЕ (демо), заменить на реальные из YClients. После правки: python -m dopamine_bot.sync_public",
  "business": {
   "name": "Dopamine studio",
   "niche": "косметология и массаж",
   "city": "Минск",
   "address": "ул. Притыцкого 2к2, 1 этаж",
   "phone": "+375 29 604-93-94",
   "phone_tel": "+375296049394",
   "instagram": "https://instagram.com/dopamine_st",
   "instagram_handle": "dopamine_st",
   "rating": {
    "value": "5.0",
    "ratings": 245,
    "reviews": 199,
    "source": "Яндекс.Карты"
   },
   "maps": {
    "yandex": "https://yandex.by/maps/?text=Dopamine%20studio%20%D0%9F%D1%80%D0%B8%D1%82%D1%8B%D1%86%D0%BA%D0%BE%D0%B3%D0%BE%202%D0%BA2%20%D0%9C%D0%B8%D0%BD%D1%81%D0%BA",
    "google": "https://www.google.com/maps/search/?api=1&query=Dopamine%20studio%20%D0%9F%D1%80%D0%B8%D1%82%D1%8B%D1%86%D0%BA%D0%BE%D0%B3%D0%BE%202%D0%BA2%20%D0%9C%D0%B8%D0%BD%D1%81%D0%BA"
   }
  },
  "booking": {
   "url": "https://n1108761.yclients.ru/",
   "service_url_template": "",
   "_note": "Ссылка на конкретную услугу: откройте услугу в их YClients-виджете, скопируйте адрес, замените id услуги на {id} и впишите сюда; id услуги - в поле yclients_id. Пока пусто - кнопка ведёт на общую страницу записи."
  },
  "timezone": "Europe/Minsk",
  "currency": "BYN",
  "price_note": "Цены, длительность и интервалы курса примерные (демо). Точные - в онлайн-записи.",
  "categories": [
   {
    "id": "clean",
    "name": "Чистки и пилинги"
   },
   {
    "id": "care",
    "name": "Уход и увлажнение"
   },
   {
    "id": "massage",
    "name": "Массаж"
   }
  ],
  "services": [
   {
    "id": "clean_us",
    "name": "Ультразвуковая чистка лица",
    "category": "clean",
    "zone": "face",
    "goal": "clean",
    "price_from": 50,
    "duration": 60,
    "repeat_days": 21,
    "yclients_id": null,
    "keys": [
     "ультразвук",
     "чистк"
    ]
   },
   {
    "id": "clean_combo",
    "name": "Комбинированная чистка лица",
    "category": "clean",
    "zone": "face",
    "goal": "clean",
    "price_from": 75,
    "duration": 90,
    "repeat_days": 28,
    "yclients_id": null,
    "keys": [
     "комбинир",
     "механическ",
     "чистк"
    ]
   },
   {
    "id": "peel",
    "name": "Поверхностный пилинг лица",
    "category": "clean",
    "zone": "face",
    "goal": "clean",
    "price_from": 60,
    "duration": 45,
    "repeat_days": 14,
    "yclients_id": null,
    "keys": [
     "пилинг"
    ]
   },
   {
    "id": "body_scrub",
    "name": "Скраб-пилинг тела",
    "category": "clean",
    "zone": "body",
    "goal": "clean",
    "price_from": 55,
    "duration": 45,
    "repeat_days": 14,
    "yclients_id": null,
    "keys": [
     "скраб",
     "пилинг тел"
    ]
   },
   {
    "id": "hydra",
    "name": "Увлажняющий уход для лица",
    "category": "care",
    "zone": "face",
    "goal": "hydrate",
    "price_from": 65,
    "duration": 60,
    "repeat_days": 21,
    "yclients_id": null,
    "keys": [
     "увлажн",
     "уход для лиц",
     "уход за лиц"
    ]
   },
   {
    "id": "mask",
    "name": "Альгинатная маска",
    "category": "care",
    "zone": "face",
    "goal": "hydrate",
    "price_from": 35,
    "duration": 30,
    "repeat_days": 7,
    "yclients_id": null,
    "keys": [
     "альгинат",
     "маск"
    ]
   },
   {
    "id": "body_wrap",
    "name": "Увлажняющее обёртывание",
    "category": "care",
    "zone": "body",
    "goal": "hydrate",
    "price_from": 70,
    "duration": 60,
    "repeat_days": 14,
    "yclients_id": null,
    "keys": [
     "обертыван"
    ]
   },
   {
    "id": "face_massage",
    "name": "Массаж лица",
    "category": "massage",
    "zone": "face",
    "goal": "relax",
    "price_from": 45,
    "duration": 40,
    "repeat_days": 7,
    "yclients_id": null,
    "keys": [
     "массаж лиц",
     "массаж"
    ]
   },
   {
    "id": "back_massage",
    "name": "Массаж спины",
    "category": "massage",
    "zone": "body",
    "goal": "relax",
    "price_from": 40,
    "duration": 40,
    "repeat_days": 7,
    "yclients_id": null,
    "keys": [
     "массаж спин",
     "спин",
     "массаж"
    ]
   },
   {
    "id": "full_massage",
    "name": "Общий расслабляющий массаж",
    "category": "massage",
    "zone": "body",
    "goal": "relax",
    "price_from": 85,
    "duration": 90,
    "repeat_days": 14,
    "yclients_id": null,
    "keys": [
     "общий массаж",
     "расслабляющ",
     "массаж"
    ]
   }
  ],
  "picker": {
   "zones": [
    {
     "id": "face",
     "name": "Лицо"
    },
    {
     "id": "body",
     "name": "Тело"
    }
   ],
   "goals": [
    {
     "id": "hydrate",
     "name": "Увлажнение"
    },
    {
     "id": "clean",
     "name": "Чистка"
    },
    {
     "id": "relax",
     "name": "Расслабление"
    }
   ],
   "budgets": [
    {
     "id": "low",
     "name": "до 50 BYN",
     "min": 0,
     "max": 50
    },
    {
     "id": "mid",
     "name": "50-80 BYN",
     "min": 50,
     "max": 80
    },
    {
     "id": "high",
     "name": "от 80 BYN",
     "min": 80,
     "max": 100000
    }
   ]
  },
  "handoff": {
   "history_messages": 8,
   "risky_keys": [
    "беремен",
    "кормлю",
    "кормлен",
    "грудн",
    "аллерги",
    "лекарств",
    "антибиот",
    "роаккутан",
    "акнекутан",
    "изотретино",
    "гормон",
    "диабет",
    "онколог",
    "давлени",
    "гипертон",
    "эпилепс",
    "варикоз",
    "тромб",
    "герпес",
    "дерматит",
    "экзем",
    "псориаз",
    "розацеа",
    "купероз",
    "воспален",
    "сыпь",
    "прыщ",
    "акне",
    "ожог",
    "рана",
    "болит",
    "температур",
    "операци",
    "кардиостимулятор",
    "ботокс",
    "филлер",
    "уколы",
    "инъекц"
   ],
   "human_keys": [
    "администратор",
    "админ",
    "человек",
    "менеджер",
    "оператор",
    "живой",
    "позовите",
    "свяжитесь",
    "перезвоните"
   ]
  },
  "ai": {
   "model": "claude-sonnet-5",
   "max_tokens": 400
  }
 },
 "faq": {
  "_comment": "Типовые вопросы. Ответы общие, без медицинских рекомендаций; всё, что про здоровье конкретного клиента, бот передаёт администратору. Тексты - черновик для согласования со студией.",
  "price_keys": [
   "прайс",
   "цены",
   "цена",
   "стоим",
   "сколько стоит",
   "почем",
   "по деньгам"
  ],
  "duration_keys": [
   "сколько длится",
   "длится",
   "длительн",
   "по времени",
   "сколько времени",
   "как долго"
  ],
  "picker_keys": [
   "подойдет",
   "подходит",
   "что посовет",
   "подобрать",
   "подбер",
   "не знаю что",
   "что выбрать",
   "посоветуй"
  ],
  "greeting_keys": [
   "привет",
   "здравств",
   "добрый день",
   "добрый вечер",
   "доброе утро",
   "hello"
  ],
  "items": [
   {
    "id": "slots",
    "title": "Есть свободное время?",
    "keys": [
     "окн",
     "окош",
     "свободн",
     "запис",
     "есть время",
     "на сегодня",
     "на завтра",
     "суббот",
     "воскресен",
     "выходн"
    ],
    "answer": "Свободные окна видно в онлайн-записи: выберите процедуру и день, в том числе выходные."
   },
   {
    "id": "address",
    "title": "Как добраться?",
    "keys": [
     "адрес",
     "где вы",
     "где находит",
     "как добрат",
     "как найти",
     "куда ехать",
     "притыцк",
     "метро",
     "парков"
    ],
    "answer": "Минск, ул. Притыцкого 2к2, 1 этаж. Маршрут - по кнопке Яндекс.Карт."
   },
   {
    "id": "contra",
    "title": "Есть противопоказания?",
    "keys": [
     "противопоказ",
     "кому нельзя",
     "ограничени"
    ],
    "answer": "Общие: воспаления и повреждения кожи в зоне процедуры, острые заболевания, температура. Для вас лично уточнит косметолог перед процедурой."
   },
   {
    "id": "prep",
    "title": "Как подготовиться?",
    "keys": [
     "подготов",
     "перед процедур",
     "перед чистк",
     "что взять",
     "макияж"
    ],
    "answer": "Ничего особенного не нужно. Если есть вопросы по уходу перед процедурой - подскажет косметолог."
   },
   {
    "id": "course",
    "title": "Нужен курс?",
    "keys": [
     "курс",
     "как часто",
     "сколько раз",
     "сколько процедур",
     "повтор",
     "интервал"
    ],
    "answer": "Многие процедуры делают курсом. Интервал зависит от процедуры, план составит косметолог. Бот напомнит, когда пора на следующую."
   },
   {
    "id": "contacts",
    "title": "Контакты",
    "keys": [
     "телефон",
     "позвон",
     "номер",
     "инстаграм",
     "instagram",
     "телеграм",
     "контакт"
    ],
    "answer": "+375 29 604-93-94 · Instagram @dopamine_st · ул. Притыцкого 2к2."
   }
  ]
 }
};
