/* Dopamine studio: message texts for the web emulators, same wording as bot/dopamine_bot/texts.py. Needs data/data.js. */
(function (root) {
  'use strict';
  const D = root.DOPA, C = D.config;
  const esc = s => String(s).replace(/[&<>"]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
  const svc = id => C.services.find(s => s.id === id);
  const faqItem = id => D.faq.items.find(f => f.id === id);
  const dur = m => { const h = Math.floor(m / 60), r = m % 60; return h && r ? h + ' ч ' + r + ' мин' : h ? h + ' ч' : r + ' мин'; };
  const svcLine = s => '• <b>' + esc(s.name) + '</b> - от ' + s.price_from + ' BYN, ~' + dur(s.duration);

  const T = {
    esc, svc, faqItem, dur, svcLine,
    greeting: () => 'Здравствуйте! Это помощник <b>' + esc(C.business.name) + '</b> 💆‍♀️<br>Подскажу цены, подберу процедуру, передам вопрос администратору.<br>Напишите вопрос или выберите кнопку.',
    priceList(){
      let h = '<b>Прайс</b> <span class="muted">(примерно, демо)</span>';
      C.categories.forEach(c => {
        h += '<br><br><b>' + esc(c.name) + '</b>';
        C.services.filter(s => s.category === c.id).forEach(s => { h += '<br>' + svcLine(s); });
      });
      return h + '<br><br><i class="muted">' + esc(C.price_note) + '</i>';
    },
    answer(r){
      if (r.price_list) return T.priceList();
      const lines = r.services.map(id => svcLine(svc(id)));
      if (r.services.length) lines.push('<i class="muted">Цены примерные (демо).</i>');
      r.faq.forEach(id => lines.push(esc(faqItem(id).answer)));
      return lines.join('<br>');
    },
    faq: id => esc(faqItem(id).answer),
    unknown: () => 'Не нашла точного ответа 🙈 Выберите тему или передайте вопрос администратору.',
    handoffClient: reason => reason === 'risky'
      ? 'Это лучше уточнит косметолог лично. Передаю вопрос администратору - ответ придёт сюда.'
      : 'Передаю администратору - ответ придёт сюда.',
    pickerQ: step => ['<b>Подбор процедуры</b> · 1/3<br>Какая зона?', '<b>Подбор процедуры</b> · 2/3<br>Какая цель?', '<b>Подбор процедуры</b> · 3/3<br>Какой бюджет?'][step],
    pickerResult: (ids, ok) => [ok ? 'Вам подойдёт:' : 'В этом бюджете нет, ближе всего:']
      .concat(ids.map(id => svcLine(svc(id))), ['<i class="muted">Цены примерные (демо). Окончательно процедуру выберет косметолог.</i>']).join('<br>'),
    reminder: s => 'Время следующей процедуры курса ✨<br><b>' + esc(s.name) + '</b> - прошло ' + s.repeat_days + ' дн.<br>Выберите удобное время:',
    adminReply: t => '💬 <b>Администратор:</b><br>' + esc(t)
  };
  root.DopaTexts = T;
})(window);
