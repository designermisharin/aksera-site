  /* ── Fleet blueprints (ak-fleet-v2): схемы тралов в масштабе, размеры в мм ── */
  (function () {
    /* ── Рисовалка: координаты в мм, x — от передней точки, y — высота над землёй ── */
    function Draw (mode, opt) {
      this.mode = mode;            /* 'measure' | 'render' */
      this.dims = !opt.noDims;
      this.fs = opt.fs || 300;
      this.out = [];
      this.b = [Infinity, Infinity, -Infinity, -Infinity];
    }
    var P = Draw.prototype;
    function r0 (v) { return Math.round(v); }
    P.grow = function (x, y) {
      var b = this.b, Y = -y;
      if (x < b[0]) b[0] = x; if (Y < b[1]) b[1] = Y;
      if (x > b[2]) b[2] = x; if (Y > b[3]) b[3] = Y;
    };
    P.add = function (s) { if (this.mode === 'render') this.out.push(s); };
    P.pts = function (a) {
      var self = this;
      return a.map(function (p) { self.grow(p[0], p[1]); return r0(p[0]) + ',' + r0(-p[1]); }).join(' ');
    };
    P.attr = function (cls) {
      if (!cls) return '';
      var s = ' class="' + cls + '"', f = this.fs;
      if (cls === 'ak-bp-alt') s += ' style="stroke-dasharray:' + r0(f * 0.22) + ' ' + r0(f * 0.16) + '"';
      if (cls === 'ak-bp-axis') s += ' style="stroke-dasharray:' + r0(f * 0.7) + ' ' + r0(f * 0.18) + ' ' + r0(f * 0.08) + ' ' + r0(f * 0.18) + '"';
      return s;
    };
    P.line = function (a, cls) { this.add('<polyline points="' + this.pts(a) + '"' + this.attr(cls) + '/>'); };
    P.poly = function (a, cls) { this.add('<polygon points="' + this.pts(a) + '"' + this.attr(cls) + '/>'); };
    P.rect = function (x1, y1, x2, y2, cls) { this.poly([[x1, y1], [x2, y1], [x2, y2], [x1, y2]], cls); };
    P.circle = function (x, y, r, cls) {
      this.grow(x - r, y - r); this.grow(x + r, y + r);
      this.add('<circle cx="' + r0(x) + '" cy="' + r0(-y) + '" r="' + r0(r) + '"' + (cls ? ' class="' + cls + '"' : '') + '/>');
    };
    P.wheel = function (x, r, fender) {
      this.circle(x, r, r); this.circle(x, r, r * 0.62, 'ak-bp-thin'); this.circle(x, r, r * 0.16);
      if (fender) {
        var R = r + 110;
        this.add('<path d="M' + r0(x - R) + ' ' + r0(-r) + ' A' + R + ' ' + R + ' 0 0 1 ' + r0(x + R) + ' ' + r0(-r) + '" class="ak-bp-thin"/>');
        this.grow(x, r + R);
      }
    };
    P.ground = function (x1, x2) { this.line([[x1, 0], [x2, 0]], 'ak-bp-ground'); };
    P.deck = function (x1, x2, top, bot) { this.rect(x1, bot, x2, top); };
    P.leg = function (x, from, down) {
      var foot = down ? 0 : 300;
      this.rect(x - 70, from, x + 70, foot + 60, 'ak-bp-thin');
      this.rect(x - 200, foot, x + 200, foot + 60);
    };
    P.stake = function (x, base, h) { this.rect(x - 55, base, x + 55, base + h, 'ak-bp-thin'); };
    /* Аппарель: от шарнира (x,y) до точки (x2,y2), толщина t */
    P.ramp = function (x, y, x2, y2, cls) {
      var dx = x2 - x, dy = y2 - y, l = Math.sqrt(dx * dx + dy * dy), t = 110;
      var nx = -dy / l * t, ny = dx / l * t;
      this.poly([[x, y], [x2, y2], [x2 + nx, y2 + ny], [x + nx, y + ny]], cls);
    };
    P.text = function (x, y, s, anchor, rot) {
      var fs = this.fs, w = s.length * fs * 0.56;
      if (rot) { this.grow(x - fs, y - w / 2); this.grow(x + fs * 0.2, y + w / 2); }
      else { this.grow(x - w / 2, y); this.grow(x + w / 2, y + fs); }
      var X = r0(x), Y = r0(-y);
      this.add('<text x="' + X + '" y="' + Y + '" text-anchor="' + (anchor || 'middle') + '" style="font-size:' + r0(fs) + 'px"' +
        (rot ? ' transform="rotate(-90 ' + X + ' ' + Y + ')"' : '') + '>' + s + '</text>');
    };
    P.arrow = function (x, y, dir) {      /* dir: 'l','r','u','d' — куда смотрит остриё */
      var a = this.fs * 0.6, w = this.fs * 0.2, p;
      if (dir === 'l') p = [[x, y], [x + a, y + w], [x + a, y - w]];
      if (dir === 'r') p = [[x, y], [x - a, y + w], [x - a, y - w]];
      if (dir === 'u') p = [[x, y], [x - w, y - a], [x + w, y - a]];
      if (dir === 'd') p = [[x, y], [x - w, y + a], [x + w, y + a]];
      this.poly(p, 'ak-bp-ah');
    };
    /* Горизонтальный размер на уровне y; e1/e2 — откуда тянуть выносные линии */
    P.dimH = function (x1, x2, y, s, e1, e2) {
      if (!this.dims) return;
      var o = this.fs * 0.4;
      if (e1 !== undefined) this.line([[x1, e1], [x1, y + (y > e1 ? o : -o)]], 'ak-bp-ext');
      if (e2 !== undefined) this.line([[x2, e2], [x2, y + (y > e2 ? o : -o)]], 'ak-bp-ext');
      this.line([[x1, y], [x2, y]], 'ak-bp-dim');
      this.arrow(x1, y, 'l'); this.arrow(x2, y, 'r');
      this.text((x1 + x2) / 2, y + this.fs * 0.3, s);
    };
    /* Вертикальный размер на линии x; e1/e2 — x, откуда тянуть выносные линии */
    P.dimV = function (x, y1, y2, s, e1, e2) {
      if (!this.dims) return;
      var o = this.fs * 0.4;
      if (e1 !== undefined) this.line([[e1, y1], [x + (x > e1 ? o : -o), y1]], 'ak-bp-ext');
      if (e2 !== undefined) this.line([[e2, y2], [x + (x > e2 ? o : -o), y2]], 'ak-bp-ext');
      this.line([[x, y1], [x, y2]], 'ak-bp-dim');
      this.arrow(x, y1, 'd'); this.arrow(x, y2, 'u');
      this.text(x - this.fs * 0.3, (y1 + y2) / 2, s, 'middle', true);
    };
    P.note = function (x, y, s) { if (this.dims) this.text(x, y, s); };

    /* Тягач (кабина над двигателем), смотрит влево, перёд в x0 */
    P.tractor = function (kind, x0) {
      var L = kind === '6x4' ? 6900 : 6100;
      this.rect(x0 + 250, 720, x0 + L, 1000);                        /* рама */
      this.poly([[x0 + 60, 520], [x0, 1450], [x0 + 40, 2650], [x0 + 200, 3700],
                 [x0 + 2250, 3760], [x0 + 2330, 3600], [x0 + 2330, 520]]);   /* кабина */
      this.poly([[x0 + 110, 2600], [x0 + 240, 3360], [x0 + 1050, 3380], [x0 + 1050, 2600]], 'ak-bp-thin');
      this.rect(x0 + 1150, 1250, x0 + 2150, 3380, 'ak-bp-thin');     /* дверь */
      this.rect(x0 + 1250, 2620, x0 + 2050, 3280, 'ak-bp-thin');
      this.rect(x0 + 10, 520, x0 + 330, 900, 'ak-bp-thin');          /* бампер */
      this.rect(x0 + 2450, 1200, x0 + 2560, 3500, 'ak-bp-thin');     /* выхлоп */
      this.rect(x0 + 2700, 600, x0 + 3900, 1150, 'ak-bp-thin');      /* бак */
      var fw = kind === '6x4' ? 5350 : 4600;
      this.rect(x0 + fw - 450, 1000, x0 + fw + 450, 1180);           /* седло */
      this.wheel(x0 + 1450, 520, true);
      if (kind === '6x4') { this.wheel(x0 + 4650, 520, true); this.wheel(x0 + 6000, 520, true); }
      else this.wheel(x0 + 5000, 520, true);
    };

    /* ── Вид сверху: y — поперёк, 0 — ось машины ── */
    P.tRect = function (x1, x2, w, cls) { this.rect(x1, -w / 2, x2, w / 2, cls); };
    P.tAxles = function (xs, w, r) {
      var self = this, t = 330, e = w / 2;
      xs.forEach(function (x) {
        self.rect(x - r, e - 40 - t, x + r, e - 40, 'ak-bp-thin');
        self.rect(x - r, -e + 40, x + r, -e + 40 + t, 'ak-bp-thin');
      });
    };
    P.axis = function (x1, x2) { this.line([[x1, 0], [x2, 0]], 'ak-bp-axis'); };

    /* ── Типы транспорта ── */
    var W1 = [22000, 23360, 24720, 26080];
    var FLEET = [
      { n: 'Трал для дорожно-строительной техники', meta: 'Тягач 6×4 · 4 оси · до 60 т',
        note: 'Низкорамный трал с гусаком: грейдеры, катки, бульдозеры, асфальтоукладчики.',
        specs: [['Длина трала', '24 080 мм'], ['Высота площадки', '1 000 мм'], ['Оси', '4 + тягач 6×4'], ['Грузоподъёмность', 'до 60 т']],
        side: function (d) {
          d.tractor('6x4', 0);
          d.poly([[3300, 1300], [3300, 1750], [7200, 1750], [7800, 650], [7800, 350], [7350, 350], [6900, 1300]]);
          d.deck(7800, 18600, 650, 350);
          d.poly([[18600, 650], [19300, 1000], [19300, 720], [18600, 350]]);
          d.deck(19300, 27380, 1000, 720);
          W1.forEach(function (x) { d.wheel(x, 390); });
          d.ground(-600, 28200);
          d.dimH(3300, 27380, 4500, '24080', 1750, 1000);
          d.dimV(28000, 0, 1000, '1000', undefined, 27380);
        } },
      { n: 'Трал-тяжеловоз, передний заезд', meta: 'Тягач 6×4 · 3 оси · до 50 т', unit: 'м',
        note: 'Тяжёлые экскаваторы 30–50 т, буровые установки, бульдозеры и трубоукладчики. Заезд спереди после отсоединения гусака.',
        specs: [['Длина автопоезда', '20,00 м'], ['Длина площадки', '11,58 м'], ['Высота площадки', '1,15 м'], ['Грузоподъёмность', 'до 50 т']],
        side: function (d) {
          d.tractor('6x4', 0);
          d.poly([[4970, 1300], [4970, 1700], [7900, 1700], [8420, 1150], [8420, 870], [7600, 1300]]);
          d.deck(8420, 20000, 1150, 870);
          [16300, 17660, 19020].forEach(function (x) { d.wheel(x, 420); });
          d.ground(-600, 20900);
          d.dimH(4970, 8420, 2900, '3,45', 1700, 1150);
          d.dimH(8420, 20000, 2900, '11,58', undefined, 1150);
          d.dimH(0, 20000, -900, '20,00', 0, 0);
          d.dimV(20600, 0, 1150, '1,15', undefined, 20000);
        } },
      { n: 'Низкорамник для спецтехники', meta: '3 оси · модульный · до 50 т',
        note: 'Дробильные установки, гусеничные и колёсные экскаваторы, катера, части вышек и другие высокие грузы: самая низкая площадка.',
        specs: [['Общая длина', '20 080 мм'], ['Длина площадки', '15 700 мм'], ['Высота гусака', '1 270 мм'], ['Грузоподъёмность', 'до 50 т']],
        side: function (d) {
          d.poly([[0, 1270], [0, 1650], [2300, 1650], [2500, 1450], [3200, 560], [3200, 260], [2800, 260], [2300, 1270]]);
          d.leg(1500, 1270, true);
          d.deck(3200, 15600, 560, 260);
          d.rect(15600, 260, 15800, 1000);
          d.deck(15800, 20080, 1000, 720);
          [16700, 18060, 19420].forEach(function (x) { d.wheel(x, 390); });
          d.ground(-900, 20600);
          d.dimH(0, 20080, 2400, '20080', 1650, 1000);
          d.dimH(0, 15700, -900, '15700', 0, 0);
          d.dimH(15700, 20080, -900, '4380', undefined, 0);
          d.dimV(-500, 0, 1270, '1270', undefined, 0);
        } },
      { n: 'Трал с задним заездом, раздвижной', meta: '3 оси · +6 м · до 45 т',
        note: 'Катки, фрезы, погрузчики, буровые, колёсная и гусеничная техника до 45 т. Заезд сзади по аппарелям, рама раздвигается на 6 м.',
        specs: [['Длина трала', '12 800 мм'], ['Аппарели', '4 030 мм'], ['Высота площадки', '860 мм'], ['Грузоподъёмность', 'до 45 т']],
        side: function (d) {
          d.poly([[0, 1150], [0, 1450], [2700, 1450], [3500, 860], [3500, 560], [3100, 560], [2500, 1150]]);
          d.leg(2100, 1150, true);
          d.deck(3500, 12800, 860, 560);
          [9000, 10360, 11720].forEach(function (x) { d.wheel(x, 390); });
          d.ramp(12800, 860, 16830, 0);
          d.ground(-300, 17400);
          d.dimH(0, 12800, 2400, '12800', 1450, 860);
          d.dimH(1200, 12800, -900, '11600', 1150, 0);
          d.dimH(12800, 16830, -900, '4030', undefined, 0);
          d.dimV(17400, 0, 860, '860', undefined, 12800);
        } },
      { n: 'Трал 2 оси, задний заезд', meta: '2 оси · аппарели 0,9 м · до 25 т',
        note: 'Компактный трал для мини-экскаваторов, погрузчиков, катков и навесного оборудования. Заезд сзади по аппарелям.',
        specs: [['Общая длина', '11 075 мм'], ['Длина площадки', '7 040 мм'], ['Ширина', '2 500 мм'], ['Грузоподъёмность', 'до 25 т']],
        side: function (d) {
          d.poly([[0, 1310], [0, 1560], [2900, 1560], [3400, 1000], [3400, 700], [3050, 700], [2600, 1310]]);
          d.leg(2200, 1310, true);
          d.deck(3400, 10650, 1000, 700);
          d.poly([[10650, 1000], [10900, 1000], [10900, 600], [10650, 700]]);
          d.ramp(10750, 1000, 11075, 3170);
          [3700, 6400, 9300].forEach(function (x) { d.stake(x, 1000, 1000); });
          [7970, 9530].forEach(function (x) { d.wheel(x, 420); });
          d.ground(-300, 12000);
          d.dimH(3400, 10440, 3700, '7040', 1000, 1000);
          d.dimH(0, 11075, -1500, '11075', 0, 0);
          d.dimH(600, 7970, -800, '7370', 1310, 0);
          d.dimH(7970, 9530, -800, '1560', undefined, 0);
          d.dimV(12100, 0, 3170, '3170 max', undefined, 11075);
          d.dimV(3450, 1000, 2000, '1000', undefined, 3650);
          d.note(10250, 2300, '20°');
        },
        top: function (d) {
          d.tRect(0, 3000, 2500); d.tRect(3000, 3400, 1500); d.tRect(3400, 10650, 2500);
          d.tRect(10650, 11075, 2500, 'ak-bp-thin');
          d.tRect(10750, 11075, 450, 'ak-bp-thin');
          d.rect(10750, 800, 11075, 1250, 'ak-bp-thin'); d.rect(10750, -1250, 11075, -800, 'ak-bp-thin');
          d.tAxles([7970, 9530], 2500, 420);
          d.axis(-300, 11400);
          d.dimV(11700, -1250, 1250, '2500', 11075, 11075);
          d.dimV(5000, -1000, 1000, '2000');
        } },
      { n: 'Трал 3 оси, задний заезд', meta: '3 оси · аппарели 0,9 м · до 40 т',
        note: 'Экскаваторы, бульдозеры, сельхозтехника и негабаритное оборудование. Стойки по бортам, заезд сзади.',
        specs: [['Общая длина', '17 150 мм'], ['Длина площадки', '11 400 мм'], ['Ширина', '2 500 мм'], ['Грузоподъёмность', 'до 40 т']],
        side: function (d) {
          d.poly([[0, 1450], [0, 1750], [3600, 1750], [4100, 1000], [4100, 700], [3700, 700], [3200, 1450]]);
          d.leg(2700, 1450, true);
          d.deck(4100, 15700, 1000, 700);
          d.rect(4100, 1000, 4220, 2600);
          d.poly([[15700, 1000], [17150, 900], [17150, 650], [15700, 700]]);
          d.ramp(16000, 1000, 16400, 3300);
          [5000, 7100, 9300, 11500, 13800].forEach(function (x) { d.stake(x, 1000, 1500); });
          [12110, 13520, 14930].forEach(function (x) { d.wheel(x, 420); });
          d.ground(-300, 17700);
          d.dimH(4100, 16400, 4500, '12300', 2600, 3300);
          d.dimH(4100, 15500, 3900, '11400', undefined, 1000);
          d.dimH(0, 17150, -1600, '17150', 0, 0);
          d.dimH(0, 1250, -900, '1250', undefined, 1450);
          d.dimH(12110, 13520, -900, '1410', 0, 0);
          d.dimH(13520, 14930, -900, '1410', undefined, 0);
          d.dimH(14930, 17150, -900, '2220', undefined, 0);
          d.dimV(4700, 1000, 2500, '1500', undefined, 5000);
        },
        top: function (d) {
          d.tRect(0, 3600, 2500); d.tRect(3600, 4100, 1500); d.tRect(4100, 15500, 2500);
          d.tRect(15500, 16450, 2500, 'ak-bp-thin');
          d.rect(15500, 750, 16450, 1250, 'ak-bp-thin'); d.rect(15500, -1250, 16450, -750, 'ak-bp-thin');
          d.tAxles([12110, 13520, 14930], 2500, 420);
          d.axis(-300, 17400);
          d.dimV(17400, -1250, 1250, '2500', 16450, 16450);
        } },
      { n: 'Трал-корыто 3 оси, передний заезд', meta: '3 оси · корыто · до 40 т',
        note: 'Опущенная «корытом» площадка даёт максимальную высоту груза. Заезд спереди после отсоединения гусака.',
        specs: [['Общая длина', '15 302 мм'], ['Длина корыта', '6 484 мм'], ['Ширина', '2 500 мм'], ['Грузоподъёмность', 'до 40 т']],
        side: function (d) {
          d.poly([[0, 1250], [0, 1550], [2700, 1550], [3082, 1250], [3082, 950], [2500, 1250]]);
          d.poly([[3082, 950], [3082, 1250], [3500, 1250], [4090, 400], [4090, 150], [3700, 150]]);
          d.deck(4090, 10574, 400, 150);
          d.poly([[10574, 400], [10900, 1050], [10900, 780], [10574, 150]]);
          d.deck(10900, 15302, 1050, 780);
          d.leg(2000, 1250, true);
          [12100, 13350, 14600].forEach(function (x) { d.wheel(x, 390); });
          d.ground(-300, 15800);
          d.dimH(4090, 10574, 2700, '6484', 400, 1050);
          d.dimH(10574, 15302, 2700, '4728', undefined, 1050);
          d.dimH(10763, 15302, 2100, '4539', 1050);
          d.dimH(0, 15302, -1600, '15302', 0, 0);
          d.dimH(0, 763, -900, '763');
          d.dimH(763, 3082, -900, '2319', 1250, 950);
          d.dimH(12100, 13350, -900, '1250', 0, 0);
          d.dimH(13350, 14600, -900, '1250', undefined, 0);
        },
        top: function (d) {
          d.tRect(0, 3082, 2500); d.tRect(3082, 4090, 2500);
          d.tRect(4090, 10574, 2500);
          d.rect(4090, 450, 10574, 1250, 'ak-bp-thin'); d.rect(4090, -1250, 10574, -450, 'ak-bp-thin');
          d.tRect(10574, 15302, 2500);
          d.tAxles([12100, 13350, 14600], 2500, 390);
          d.axis(-300, 15600);
          d.dimV(15900, -1250, 1250, '2500', 15302, 15302);
        } },
      { n: 'Трал 4 оси, задний заезд', meta: '4 оси · аппарели 0,9 м · до 50 т',
        note: 'Полунизкорамный трал: площадка над колёсами по всей длине, уширители до 3 030 мм.',
        specs: [['Общая длина', '14 890 мм'], ['Длина площадки', '11 002 мм'], ['Ширина', '2 540 мм'], ['Грузоподъёмность', 'до 50 т']],
        side: function (d) {
          d.poly([[0, 1600], [0, 2000], [3300, 2000], [3888, 1260], [3888, 960], [3500, 960], [2900, 1600]]);
          d.leg(2400, 1600, true);
          d.deck(3888, 13622, 1260, 960);
          d.poly([[13622, 1260], [14100, 1260], [14100, 900], [13622, 960]]);
          d.ramp(14100, 1260, 14890, 2300);
          [8610, 9970, 11330, 12690].forEach(function (x) { d.wheel(x, 420); });
          d.ground(-900, 15400);
          d.dimH(3888, 14890, 3500, '11002', 1260, 2300);
          d.dimH(3888, 13622, 2900, '9734', undefined, 1260);
          d.dimH(0, 14890, -1600, '14890', 0, 0);
          d.dimH(0, 1050, -900, '1050');
          d.dimH(1050, 8610, -900, '7560', 1600, 0);
          d.dimH(8610, 9970, -900, '1360', undefined, 0);
          d.dimH(9970, 11330, -900, '1360', undefined, 0);
          d.dimH(11330, 12690, -900, '1360', undefined, 0);
          d.dimV(-500, 0, 1600, '1600', undefined, 0);
          d.dimV(6400, 0, 1260, '1260');
        },
        top: function (d) {
          d.tRect(0, 3300, 2540); d.tRect(3300, 3888, 1600); d.tRect(3888, 13622, 2540);
          d.tRect(5200, 13000, 3030, 'ak-bp-alt');
          d.tRect(13622, 14890, 2540, 'ak-bp-thin');
          d.rect(14100, 700, 14890, 1270, 'ak-bp-thin'); d.rect(14100, -1270, 14890, -700, 'ak-bp-thin');
          d.tAxles([8610, 9970, 11330, 12690], 2540, 420);
          d.axis(-300, 15200);
          d.dimV(15300, -1270, 1270, '2540 max', 14890, 14890);
          d.dimV(16200, -1515, 1515, '3030 max', 13000, 13000);
        } },
      { n: 'Трал 5 осей, задний заезд', meta: '5 осей · аппарели 0,3–0,6 м · до 70 т',
        note: 'Тяжёлая техника и оборудование до 70 т. Заезд сзади по аппарелям, площадка над колёсами.',
        specs: [['Общая длина', '16 550 мм'], ['Длина площадки', '11 950 мм'], ['Высота аппарелей', '3 150 мм max'], ['Грузоподъёмность', 'до 70 т']],
        side: function (d) {
          d.poly([[0, 1370], [0, 1650], [2800, 1650], [3300, 1000], [3300, 700], [2950, 700], [2500, 1370]]);
          d.leg(2100, 1370, true);
          d.deck(3300, 15250, 1000, 700);
          d.poly([[15250, 1000], [16550, 950], [16550, 700], [15250, 700]]);
          d.ramp(15900, 1000, 16300, 3150);
          d.ramp(16550, 950, 21000, 0, 'ak-bp-alt');
          [9530, 10890, 12250, 13610, 14970].forEach(function (x) { d.wheel(x, 390); });
          d.ground(-300, 21300);
          d.dimH(3300, 15250, 3800, '11950', 1000, 1000);
          d.dimH(0, 16550, -1500, '16550', 0, 0);
          d.dimH(9530, 10890, -800, '1360', 0, 0);
          d.dimH(10890, 12250, -800, '1360', undefined, 0);
          d.dimH(12250, 13610, -800, '1360', undefined, 0);
          d.dimH(13610, 14970, -800, '1360', undefined, 0);
          d.dimV(17300, 0, 3150, '3150 max', undefined, 16300);
        },
        top: function (d) {
          d.tRect(0, 2800, 2500); d.tRect(2800, 3300, 1500); d.tRect(3300, 15250, 2500);
          d.tRect(15250, 16550, 2500, 'ak-bp-thin');
          d.rect(15900, 700, 16550, 1250, 'ak-bp-thin'); d.rect(15900, -1250, 16550, -700, 'ak-bp-thin');
          d.tAxles([9530, 10890, 12250, 13610, 14970], 2500, 390);
          d.axis(-300, 16900);
          d.dimV(17200, -1250, 1250, '2500', 16550, 16550);
        } },
      { n: 'Трал 6 осей, раздвижной', meta: '6 осей · +7,3 м · до 90 т',
        note: 'Раздвижная рама +7 300 мм для длинномерных и тяжёлых грузов до 90 т. Заезд сзади, аппарели 3 310 мм.',
        specs: [['Длина', '14 950 + 7 300 мм'], ['Длина площадки', '11 000 + 7 300 мм'], ['Высота площадки', '920 мм'], ['Грузоподъёмность', 'до 90 т']],
        side: function (d) {
          d.poly([[0, 1300], [0, 1980], [2700, 1980], [3650, 1350], [3950, 920], [3950, 620], [3400, 620], [2700, 1300]]);
          d.leg(2300, 1300, true);
          d.deck(3950, 14950, 920, 620);
          d.ramp(14950, 920, 18260, 0);
          d.ramp(14950, 920, 15400, 3900, 'ak-bp-alt');
          [7010, 8370, 9730, 11090, 12450, 13810].forEach(function (x) { d.wheel(x, 390); });
          d.ground(-900, 18800);
          d.dimH(0, 14950, 5300, '14950 + 7300 = 22250', 1980, 3900);
          d.dimH(3950, 14950, 4500, '11000 + 7300 = 18300', 920);
          d.dimH(0, 3950, 3000, '3950', undefined, 920);
          d.dimH(1180, 7010, -800, '5810 + 7300 = 13110', 1300, 0);
          [7010, 8370, 9730, 11090, 12450].forEach(function (x) { d.dimH(x, x + 1360, -800, '1360', undefined, 0); });
          d.dimH(13810, 14950, -800, '1160', undefined, 0);
          d.dimH(14950, 18260, -800, '3310', undefined, 0);
          d.dimH(1180, 14950, -1600, '13750 + 7300 = 21050');
          d.dimV(-500, 0, 1300, '1300', undefined, 0);
          d.dimV(18900, 0, 920, '920', undefined, 14950);
          d.note(16900, 700, '12°');
        },
        top: function (d) {
          d.tRect(0, 2700, 2550); d.tRect(2700, 3950, 1600); d.tRect(3950, 14950, 2550);
          d.tRect(4400, 14500, 3150, 'ak-bp-alt');
          d.rect(14950, 600, 18260, 1200, 'ak-bp-thin'); d.rect(14950, -1200, 18260, -600, 'ak-bp-thin');
          d.tAxles([7010, 8370, 9730, 11090, 12450, 13810], 2550, 390);
          d.axis(-300, 18500);
          d.dimV(18800, -1275, 1275, '2550', 14950, 14950);
          d.dimV(19800, -1575, 1575, '3150 max', 14500, 14500);
        } },
      { n: 'Трал 7 осей, раздвижной', meta: '7 осей · +8,5 м · до 100 т',
        note: 'Самый грузоподъёмный трал: тяжёлая техника и оборудование до 100 т, рама раздвигается на 8 500 мм.',
        specs: [['Длина от шкворня', '14 500 + 8 500 мм'], ['Длина площадки', '12 000 + 8 500 мм'], ['Высота площадки', '950 ± 100 мм'], ['Грузоподъёмность', 'до 100 т']],
        side: function (d) {
          d.poly([[0, 1250], [0, 1510], [2100, 1510], [3100, 1100], [3600, 950], [3600, 650], [3100, 650], [2100, 1250]]);
          d.leg(1800, 1250, true);
          d.deck(3600, 15600, 950, 650);
          d.poly([[15600, 950], [16090, 860], [16090, 700], [15600, 650]]);
          [6200, 7560, 8920, 10280, 11640, 13000, 14360].forEach(function (x) { d.wheel(x, 390); });
          d.ground(-300, 16600);
          d.dimH(3600, 15600, 2700, '12000 + 8500', 950, 950);
          d.dimH(1100, 6200, -800, '5100 + 8500', 1250, 0);
          [6200, 7560, 8920, 10280, 11640, 13000].forEach(function (x) { d.dimH(x, x + 1360, -800, '1360', undefined, 0); });
          d.dimH(14360, 15600, -800, '1240', undefined, 0);
          d.dimH(1100, 10280, -1600, '9180 + 8500', undefined, 0);
          d.dimH(1100, 15600, -2400, '14500 + 8500', undefined, 0);
          d.dimV(16700, 0, 950, '950 ±100', undefined, 16090);
        },
        top: function (d) {
          d.tRect(0, 2100, 2480); d.tRect(2100, 3600, 1600); d.tRect(3600, 15600, 2540);
          d.tRect(3800, 15400, 3000, 'ak-bp-alt');
          d.tAxles([6200, 7560, 8920, 10280, 11640, 13000, 14360], 2540, 390);
          d.axis(-300, 16000);
          d.dimV(16300, -1270, 1270, '2540', 15600, 15600);
          d.dimV(17300, -1500, 1500, '3000 опция', 15400, 15400);
        } },
      { n: 'Низкорамник для крупногабаритных конструкций', meta: 'Тягач 4×2 · 3 оси · +6 м · до 40 т',
        note: 'Модули, бытовки, гаражи, комбайны и металлоконструкции. Ступенчатая площадка, рама раздвигается на 6 м.',
        specs: [['Длина автопоезда', '16 000 мм'], ['Длина площадки', '13 000 мм'], ['Высота площадки', '1 000 мм'], ['Грузоподъёмность', 'до 40 т']],
        side: function (d) {
          d.tractor('4x2', 0);
          d.deck(3000, 6400, 1500, 1200);
          d.rect(3000, 1500, 3150, 2300);
          d.poly([[6400, 1500], [6700, 650], [6700, 380], [6400, 1200]]);
          d.deck(6700, 11000, 650, 380);
          d.poly([[11000, 650], [11400, 1000], [11400, 720], [11000, 380]]);
          d.deck(11400, 16000, 1000, 720);
          [12280, 13640, 15000].forEach(function (x) { d.wheel(x, 390); });
          d.ground(-600, 16900);
          d.dimH(3000, 16000, 4500, '13000', 2300, 1000);
          d.dimH(0, 16000, -900, '16000', 0, 0);
          d.dimV(16600, 0, 1000, '1000', undefined, 16000);
        } },
      { n: 'Площадка 13,6 м для строений', meta: 'Тягач 4×2 · 3 оси · до 30 т',
        note: 'Бытовки, вагончики, контейнеры, ёмкости, резервуары, трансформаторы и модульные котельные.',
        specs: [['Длина автопоезда', '16 755 мм'], ['Длина площадки', '13 600 мм'], ['Высота площадки', '1 000 мм'], ['Грузоподъёмность', 'до 30 т']],
        side: function (d) {
          d.tractor('4x2', 0);
          d.deck(3155, 6000, 1450, 1200);
          d.rect(3155, 1450, 3300, 2300);
          d.poly([[6000, 1450], [6400, 1000], [6400, 750], [6000, 1200]]);
          d.deck(6400, 16755, 1000, 750);
          d.poly([[15300, 750], [16755, 750], [16755, 320]], 'ak-bp-thin');
          [11900, 13260, 14620].forEach(function (x) { d.wheel(x, 420); });
          d.ground(-600, 17600);
          d.dimH(3155, 16755, 4500, '13600', 2300, 1000);
          d.dimH(0, 16755, -900, '16755', 0, 0);
          d.dimV(17300, 0, 1000, '1000', undefined, 16755);
        } }
    ];

    /* Еврофуры: полуприцеп без тягача, как на схеме 16,5 м */
    function euroSide (L, axles, kind, full) {
      return function (d) {
        d.rect(0, 1000, L, 1255);
        if (kind === 'reefer') {
          d.rect(0, 1255, L, 4000);
          for (var x = 1200; x < L; x += 1200) d.line([[x, 1255], [x, 4000]], 'ak-bp-thin');
          d.rect(-380, 2300, 0, 3700); d.line([[-380, 2800], [0, 2800]], 'ak-bp-thin');
        } else {
          d.rect(0, 1255, L, 3965); d.rect(0, 3965, L, 4000);
          d.line([[0, 1700], [L, 1700]], 'ak-bp-thin');
          for (var y = 600; y < L; y += 600) d.line([[y, 1255], [y, 1700]], 'ak-bp-thin');
          for (var z = 2400; z < L; z += 2400) d.line([[z, 1700], [z, 3965]], 'ak-bp-thin');
        }
        d.rect(L - 250, 500, L - 120, 1000, 'ak-bp-thin');
        d.leg(4000, 1000, true);
        axles.forEach(function (x) { d.wheel(x, 480, true); });
        d.ground(-600, L + 1500);
        d.dimH(0, L, 4700, String(L), 4000, 4000);
        d.dimV(L + 1300, 0, 4000, '4000', undefined, L);
        if (full) {
          d.dimV(L + 500, 1255, 3965, '2710', L, L);
          d.dimV(L + 500, 0, 1255, '1255', undefined, L);
          d.dimH(0, 1675, -800, '1675', 0);
          d.dimH(1675, 9295, -800, '7620', 1000, 0);
          d.dimH(9295, 10605, -800, '1310', undefined, 0);
          d.dimH(10605, 11915, -800, '1310', undefined, 0);
        }
      };
    }
    FLEET.push(
      { n: 'Еврофура-тент 92 м³, 13,6 м', meta: 'Полуприцеп · 3 оси · 20 т · 92 м³',
        note: 'Тентовый полуприцеп: загрузка сзади, сбоку и сверху. Паллеты, оборудование, стройматериалы.',
        specs: [['Длина кузова', '13 600 мм'], ['Ширина', '2 550 мм'], ['Высота', '4 000 мм'], ['Вместимость', '20 т · 92 м³']],
        side: euroSide(13600, [9100, 10410, 11720], 'tent') },
      { n: 'Еврофура-тент 110 м³, удлинённая 16 м', meta: 'Полуприцеп · 3 оси · 25 т · 110 м³',
        note: 'Удлинённая тентованная площадка 16,5 м: конструкции, бытовки, модули, металлоконструкции и ёмкости.',
        specs: [['Длина кузова', '16 500 мм'], ['Высота тента', '2 710 мм'], ['Высота', '4 000 мм'], ['Вместимость', '25 т · 110 м³']],
        side: euroSide(16500, [9295, 10605, 11915], 'tent', true) },
      { n: 'Еврофура-термос 80 м³', meta: 'Полуприцеп · 3 оси · −20…+12 °C',
        note: 'Изотермический фургон с холодильной установкой: температурный режим от −20 до +12 °C.',
        specs: [['Длина кузова', '13 600 мм'], ['Ширина', '2 550 мм'], ['Высота', '4 000 мм'], ['Вместимость', '20 т · 80 м³']],
        side: euroSide(13600, [9100, 10410, 11720], 'reefer') }
    );

    /* Сборка SVG: первый проход меряет габарит, второй рисует с подобранным кеглем */
    function build (fn, opt, label) {
      opt = opt || {};
      var m = new Draw('measure', { noDims: true });
      fn(m);
      var w = m.b[2] - m.b[0];
      var fs = Math.max(w / (opt.small ? 40 : 66), 150);
      var d = new Draw('render', { noDims: opt.noDims, fs: fs });
      fn(d);
      var b = d.b, pad = fs * 0.8;
      var vb = [b[0] - pad, b[1] - pad, b[2] - b[0] + pad * 2, b[3] - b[1] + pad * 2].map(r0).join(' ');
      return '<svg viewBox="' + vb + '" preserveAspectRatio="xMidYMax meet" role="img" aria-label="' + label + '">' + d.out.join('') + '</svg>';
    }

    var modal = document.getElementById('vb-w3k-modal');
    var cards = root.querySelectorAll('.ak-fl__card');
    cards.forEach(function (card) {
      var v = FLEET[+card.getAttribute('data-ak-fl')];
      var pv = card.querySelector('.ak-fl__pv');
      if (v && pv) pv.innerHTML = build(v.side, { noDims: true, small: true }, 'Схема: ' + v.n);
    });
    if (!modal) return;
    var mIndex = document.getElementById('vb-w3k-modal-index');
    var mTitle = document.getElementById('vb-w3k-modal-title');
    var mSub   = document.getElementById('vb-w3k-modal-sub');
    var bpSide = document.getElementById('vb-w3k-bp-side');
    var bpTop  = document.getElementById('vb-w3k-bp-top');
    var topBox = bpTop ? bpTop.parentNode : null;
    var mSpecs = document.getElementById('vb-w3k-modal-specs');
    var closeBtn = modal.querySelector('.vb-w3k__modal-close');
    var lastFocus = null;

    function openModal (i) {
      var v = FLEET[i];
      if (!v) return;
      mIndex.textContent = 'Тип ' + (i < 9 ? '0' : '') + (i + 1) + ' · ' + v.meta;
      mTitle.textContent = v.n;
      mSub.textContent = v.note + (v.unit === 'м' ? ' Размеры — в метрах.' : ' Размеры — в миллиметрах.');
      bpSide.innerHTML = build(v.side, {}, 'Схема, вид сбоку: ' + v.n);
      if (v.top) { bpTop.innerHTML = build(v.top, {}, 'Схема, вид сверху: ' + v.n); topBox.hidden = false; }
      else { bpTop.innerHTML = ''; topBox.hidden = true; }
      while (mSpecs.firstChild) mSpecs.removeChild(mSpecs.firstChild);
      v.specs.forEach(function (p) {
        var cell = document.createElement('div'); cell.className = 'vb-w3k__spec';
        var val = document.createElement('div'); val.className = 'vb-w3k__spec-val'; val.textContent = p[1];
        var key = document.createElement('div'); key.className = 'vb-w3k__spec-key'; key.textContent = p[0];
        cell.appendChild(val); cell.appendChild(key); mSpecs.appendChild(cell);
      });
      lastFocus = document.activeElement;
      modal.hidden = false;
      document.body.style.overflow = 'hidden';
      closeBtn.focus();
    }

    function closeModal () {
      if (modal.hidden) return;
      modal.hidden = true;
      document.body.style.overflow = '';
      if (lastFocus && lastFocus.focus) lastFocus.focus();
    }

    modal.addEventListener('click', function (e) {
      if (e.target.closest('[data-w3k-close]')) closeModal();
    });
    document.addEventListener('keydown', function (e) {
      if (!modal.hidden && e.key === 'Escape') closeModal();
    });
    cards.forEach(function (card) {
      card.addEventListener('click', function () { openModal(+card.getAttribute('data-ak-fl')); });
    });
    window.akFleet = { list: FLEET, build: build, open: openModal };
  }());
