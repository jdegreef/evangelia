import { OWB_SITE_URL } from './config';

/** Book names for showing references like JHN.3.16-18 as "John 3:16–18". */
const CODES = 'GEN EXO LEV NUM DEU JOS JDG RUT 1SA 2SA 1KI 2KI 1CH 2CH EZR NEH EST JOB PSA PRO ECC SNG ISA JER LAM EZK DAN HOS JOL AMO OBA JON MIC NAM HAB ZEP HAG ZEC MAL MAT MRK LUK JHN ACT ROM 1CO 2CO GAL EPH PHP COL 1TH 2TH 1TI 2TI TIT PHM HEB JAS 1PE 2PE 1JN 2JN 3JN JUD REV'.split(' ');

const NAMES: Record<string, string[]> = {
	en: 'Genesis|Exodus|Leviticus|Numbers|Deuteronomy|Joshua|Judges|Ruth|1 Samuel|2 Samuel|1 Kings|2 Kings|1 Chronicles|2 Chronicles|Ezra|Nehemiah|Esther|Job|Psalm|Proverbs|Ecclesiastes|Song of Songs|Isaiah|Jeremiah|Lamentations|Ezekiel|Daniel|Hosea|Joel|Amos|Obadiah|Jonah|Micah|Nahum|Habakkuk|Zephaniah|Haggai|Zechariah|Malachi|Matthew|Mark|Luke|John|Acts|Romans|1 Corinthians|2 Corinthians|Galatians|Ephesians|Philippians|Colossians|1 Thessalonians|2 Thessalonians|1 Timothy|2 Timothy|Titus|Philemon|Hebrews|James|1 Peter|2 Peter|1 John|2 John|3 John|Jude|Revelation'.split('|'),
	es: 'Génesis|Éxodo|Levítico|Números|Deuteronomio|Josué|Jueces|Rut|1 Samuel|2 Samuel|1 Reyes|2 Reyes|1 Crónicas|2 Crónicas|Esdras|Nehemías|Ester|Job|Salmo|Proverbios|Eclesiastés|Cantares|Isaías|Jeremías|Lamentaciones|Ezequiel|Daniel|Oseas|Joel|Amós|Abdías|Jonás|Miqueas|Nahúm|Habacuc|Sofonías|Hageo|Zacarías|Malaquías|Mateo|Marcos|Lucas|Juan|Hechos|Romanos|1 Corintios|2 Corintios|Gálatas|Efesios|Filipenses|Colosenses|1 Tesalonicenses|2 Tesalonicenses|1 Timoteo|2 Timoteo|Tito|Filemón|Hebreos|Santiago|1 Pedro|2 Pedro|1 Juan|2 Juan|3 Juan|Judas|Apocalipsis'.split('|'),
	pt: 'Gênesis|Êxodo|Levítico|Números|Deuteronômio|Josué|Juízes|Rute|1 Samuel|2 Samuel|1 Reis|2 Reis|1 Crônicas|2 Crônicas|Esdras|Neemias|Ester|Jó|Salmo|Provérbios|Eclesiastes|Cântico dos Cânticos|Isaías|Jeremias|Lamentações|Ezequiel|Daniel|Oseias|Joel|Amós|Obadias|Jonas|Miqueias|Naum|Habacuque|Sofonias|Ageu|Zacarias|Malaquias|Mateus|Marcos|Lucas|João|Atos|Romanos|1 Coríntios|2 Coríntios|Gálatas|Efésios|Filipenses|Colossenses|1 Tessalonicenses|2 Tessalonicenses|1 Timóteo|2 Timóteo|Tito|Filemom|Hebreus|Tiago|1 Pedro|2 Pedro|1 João|2 João|3 João|Judas|Apocalipse'.split('|'),
	fr: 'Genèse|Exode|Lévitique|Nombres|Deutéronome|Josué|Juges|Ruth|1 Samuel|2 Samuel|1 Rois|2 Rois|1 Chroniques|2 Chroniques|Esdras|Néhémie|Esther|Job|Psaume|Proverbes|Ecclésiaste|Cantique des cantiques|Ésaïe|Jérémie|Lamentations|Ézéchiel|Daniel|Osée|Joël|Amos|Abdias|Jonas|Michée|Nahoum|Habacuc|Sophonie|Aggée|Zacharie|Malachie|Matthieu|Marc|Luc|Jean|Actes|Romains|1 Corinthiens|2 Corinthiens|Galates|Éphésiens|Philippiens|Colossiens|1 Thessaloniciens|2 Thessaloniciens|1 Timothée|2 Timothée|Tite|Philémon|Hébreux|Jacques|1 Pierre|2 Pierre|1 Jean|2 Jean|3 Jean|Jude|Apocalypse'.split('|'),
	id: 'Kejadian|Keluaran|Imamat|Bilangan|Ulangan|Yosua|Hakim-hakim|Rut|1 Samuel|2 Samuel|1 Raja-raja|2 Raja-raja|1 Tawarikh|2 Tawarikh|Ezra|Nehemia|Ester|Ayub|Mazmur|Amsal|Pengkhotbah|Kidung Agung|Yesaya|Yeremia|Ratapan|Yehezkiel|Daniel|Hosea|Yoel|Amos|Obaja|Yunus|Mikha|Nahum|Habakuk|Zefanya|Hagai|Zakharia|Maleakhi|Matius|Markus|Lukas|Yohanes|Kisah Para Rasul|Roma|1 Korintus|2 Korintus|Galatia|Efesus|Filipi|Kolose|1 Tesalonika|2 Tesalonika|1 Timotius|2 Timotius|Titus|Filemon|Ibrani|Yakobus|1 Petrus|2 Petrus|1 Yohanes|2 Yohanes|3 Yohanes|Yudas|Wahyu'.split('|'),
	sw: 'Mwanzo|Kutoka|Mambo ya Walawi|Hesabu|Kumbukumbu la Torati|Yoshua|Waamuzi|Ruthu|1 Samweli|2 Samweli|1 Wafalme|2 Wafalme|1 Mambo ya Nyakati|2 Mambo ya Nyakati|Ezra|Nehemia|Esta|Ayubu|Zaburi|Mithali|Mhubiri|Wimbo Ulio Bora|Isaya|Yeremia|Maombolezo|Ezekieli|Danieli|Hosea|Yoeli|Amosi|Obadia|Yona|Mika|Nahumu|Habakuki|Sefania|Hagai|Zekaria|Malaki|Mathayo|Marko|Luka|Yohana|Matendo|Warumi|1 Wakorintho|2 Wakorintho|Wagalatia|Waefeso|Wafilipi|Wakolosai|1 Wathesalonike|2 Wathesalonike|1 Timotheo|2 Timotheo|Tito|Filemoni|Waebrania|Yakobo|1 Petro|2 Petro|1 Yohana|2 Yohana|3 Yohana|Yuda|Ufunuo'.split('|'),
	hi: 'उत्पत्ति|निर्गमन|लैव्यव्यवस्था|गिनती|व्यवस्थाविवरण|यहोशू|न्यायियों|रूत|1 शमूएल|2 शमूएल|1 राजा|2 राजा|1 इतिहास|2 इतिहास|एज्रा|नहेम्याह|एस्तेर|अय्यूब|भजन|नीतिवचन|सभोपदेशक|श्रेष्ठगीत|यशायाह|यिर्मयाह|विलापगीत|यहेजकेल|दानिय्येल|होशे|योएल|आमोस|ओबद्याह|योना|मीका|नहूम|हबक्कूक|सपन्याह|हाग्गै|जकर्याह|मलाकी|मत्ती|मरकुस|लूका|यूहन्ना|प्रेरितों के काम|रोमियों|1 कुरिन्थियों|2 कुरिन्थियों|गलातियों|इफिसियों|फिलिप्पियों|कुलुस्सियों|1 थिस्सलुनीकियों|2 थिस्सलुनीकियों|1 तीमुथियुस|2 तीमुथियुस|तीतुस|फिलेमोन|इब्रानियों|याकूब|1 पतरस|2 पतरस|1 यूहन्ना|2 यूहन्ना|3 यूहन्ना|यहूदा|प्रकाशितवाक्य'.split('|'),
	zh: '创世记|出埃及记|利未记|民数记|申命记|约书亚记|士师记|路得记|撒母耳记上|撒母耳记下|列王纪上|列王纪下|历代志上|历代志下|以斯拉记|尼希米记|以斯帖记|约伯记|诗篇|箴言|传道书|雅歌|以赛亚书|耶利米书|耶利米哀歌|以西结书|但以理书|何西阿书|约珥书|阿摩司书|俄巴底亚书|约拿书|弥迦书|那鸿书|哈巴谷书|西番雅书|哈该书|撒迦利亚书|玛拉基书|马太福音|马可福音|路加福音|约翰福音|使徒行传|罗马书|哥林多前书|哥林多后书|加拉太书|以弗所书|腓立比书|歌罗西书|帖撒罗尼迦前书|帖撒罗尼迦后书|提摩太前书|提摩太后书|提多书|腓利门书|希伯来书|雅各书|彼得前书|彼得后书|约翰一书|约翰二书|约翰三书|犹大书|启示录'.split('|'),
	ar: 'التكوين|الخروج|اللاويين|العدد|التثنية|يشوع|القضاة|راعوث|صموئيل الأول|صموئيل الثاني|الملوك الأول|الملوك الثاني|أخبار الأيام الأول|أخبار الأيام الثاني|عزرا|نحميا|أستير|أيوب|مزمور|الأمثال|الجامعة|نشيد الأنشاد|إشعياء|إرميا|مراثي إرميا|حزقيال|دانيال|هوشع|يوئيل|عاموس|عوبديا|يونان|ميخا|ناحوم|حبقوق|صفنيا|حجي|زكريا|ملاخي|متى|مرقس|لوقا|يوحنا|أعمال الرسل|رومية|كورنثوس الأولى|كورنثوس الثانية|غلاطية|أفسس|فيلبي|كولوسي|تسالونيكي الأولى|تسالونيكي الثانية|تيموثاوس الأولى|تيموثاوس الثانية|تيطس|فليمون|العبرانيين|يعقوب|بطرس الأولى|بطرس الثانية|يوحنا الأولى|يوحنا الثانية|يوحنا الثالثة|يهوذا|الرؤيا'.split('|'),
	fa: 'پیدایش|خروج|لاویان|اعداد|تثنیه|یوشع|داوران|روت|اول سموئیل|دوم سموئیل|اول پادشاهان|دوم پادشاهان|اول تواریخ|دوم تواریخ|عزرا|نحمیا|استر|ایوب|مزمور|امثال|جامعه|غزل غزل‌ها|اشعیا|ارمیا|مراثی|حزقیال|دانیال|هوشع|یوئیل|عاموس|عوبدیا|یونس|میکا|ناحوم|حبقوق|صفنیا|حجی|زکریا|ملاکی|متی|مرقس|لوقا|یوحنا|اعمال رسولان|رومیان|اول قرنتیان|دوم قرنتیان|غلاطیان|افسسیان|فیلیپیان|کولسیان|اول تسالونیکیان|دوم تسالونیکیان|اول تیموتائوس|دوم تیموتائوس|تیتوس|فلیمون|عبرانیان|یعقوب|اول پطرس|دوم پطرس|اول یوحنا|دوم یوحنا|سوم یوحنا|یهودا|مکاشفه'.split('|'),
	tl: 'Genesis|Exodo|Levitico|Mga Bilang|Deuteronomio|Josue|Mga Hukom|Ruth|1 Samuel|2 Samuel|1 Mga Hari|2 Mga Hari|1 Cronica|2 Cronica|Ezra|Nehemias|Ester|Job|Awit|Mga Kawikaan|Mangangaral|Awit ng mga Awit|Isaias|Jeremias|Mga Panaghoy|Ezekiel|Daniel|Oseas|Joel|Amos|Obadias|Jonas|Mikas|Nahum|Habakuk|Zefanias|Hagai|Zacarias|Malakias|Mateo|Marcos|Lucas|Juan|Mga Gawa|Mga Taga-Roma|1 Mga Taga-Corinto|2 Mga Taga-Corinto|Mga Taga-Galacia|Mga Taga-Efeso|Mga Taga-Filipos|Mga Taga-Colosas|1 Mga Taga-Tesalonica|2 Mga Taga-Tesalonica|1 Timoteo|2 Timoteo|Tito|Filemon|Mga Hebreo|Santiago|1 Pedro|2 Pedro|1 Juan|2 Juan|3 Juan|Judas|Pahayag'.split('|'),
	ko: '창세기|출애굽기|레위기|민수기|신명기|여호수아|사사기|룻기|사무엘상|사무엘하|열왕기상|열왕기하|역대상|역대하|에스라|느헤미야|에스더|욥기|시편|잠언|전도서|아가|이사야|예레미야|예레미야애가|에스겔|다니엘|호세아|요엘|아모스|오바댜|요나|미가|나훔|하박국|스바냐|학개|스가랴|말라기|마태복음|마가복음|누가복음|요한복음|사도행전|로마서|고린도전서|고린도후서|갈라디아서|에베소서|빌립보서|골로새서|데살로니가전서|데살로니가후서|디모데전서|디모데후서|디도서|빌레몬서|히브리서|야고보서|베드로전서|베드로후서|요한일서|요한이서|요한삼서|유다서|요한계시록'.split('|'),
	ru: 'Бытие|Исход|Левит|Числа|Второзаконие|Иисус Навин|Судьи|Руфь|1 Самуила|2 Самуила|1 Царей|2 Царей|1 Летопись|2 Летопись|Ездра|Неемия|Есфирь|Иов|Псалом|Притчи|Екклесиаст|Песнь песней|Исаия|Иеремия|Плач Иеремии|Иезекииль|Даниил|Осия|Иоиль|Амос|Авдий|Иона|Михей|Наум|Аввакум|Софония|Аггей|Захария|Малахия|От Матфея|От Марка|От Луки|От Иоанна|Деяния|Римлянам|1 Коринфянам|2 Коринфянам|Галатам|Ефесянам|Филиппийцам|Колоссянам|1 Фессалоникийцам|2 Фессалоникийцам|1 Тимофею|2 Тимофею|Титу|Филимону|Евреям|Иакова|1 Петра|2 Петра|1 Иоанна|2 Иоанна|3 Иоанна|Иуды|Откровение'.split('|'),
	ja: '創世記|出エジプト記|レビ記|民数記|申命記|ヨシュア記|士師記|ルツ記|サムエル記上|サムエル記下|列王記上|列王記下|歴代誌上|歴代誌下|エズラ記|ネヘミヤ記|エステル記|ヨブ記|詩編|箴言|コヘレトの言葉|雅歌|イザヤ書|エレミヤ書|哀歌|エゼキエル書|ダニエル書|ホセア書|ヨエル書|アモス書|オバデヤ書|ヨナ書|ミカ書|ナホム書|ハバクク書|ゼファニヤ書|ハガイ書|ゼカリヤ書|マラキ書|マタイによる福音書|マルコによる福音書|ルカによる福音書|ヨハネによる福音書|使徒言行録|ローマの信徒への手紙|コリントの信徒への手紙一|コリントの信徒への手紙二|ガラテヤの信徒への手紙|エフェソの信徒への手紙|フィリピの信徒への手紙|コロサイの信徒への手紙|テサロニケの信徒への手紙一|テサロニケの信徒への手紙二|テモテへの手紙一|テモテへの手紙二|テトスへの手紙|フィレモンへの手紙|ヘブライ人への手紙|ヤコブの手紙|ペトロの手紙一|ペトロの手紙二|ヨハネの手紙一|ヨハネの手紙二|ヨハネの手紙三|ユダの手紙|ヨハネの黙示録'.split('|'),
};

/** Whether text is a reference to a book of the Bible, such as "JHN.3.16". */
export function isRef(text: string): boolean {
	const m = /^([1-3]?[A-Z]{2,3})\.\d+(?:\.\d+(?:-\d+)?)?$/.exec(text);
	return m !== null && CODES.includes(m[1]);
}

export function formatRef(ref: string, locale: string): string {
	const m = /^([1-3]?[A-Z]{2,3})\.(\d+)(?:\.(\d+)(?:-(\d+))?)?$/.exec(ref);
	if (!m) return ref;
	const index = CODES.indexOf(m[1]);
	const book = (NAMES[locale] ?? NAMES.en)[index] ?? m[1];
	if (!m[3]) return `${book} ${m[2]}`;
	return `${book} ${m[2]}:${m[3]}${m[4] ? `–${m[4]}` : ''}`;
}

/**
 * The passage on Open Word Bible, in the reader's language.
 *
 * Chapters are /<book, lower case>/<chapter>/ with a #v<verse> anchor, and
 * every language but English has a /<lang>/ prefix: /es/jhn/3/#v16 (from
 * open-word-bible's scripts/build_site.py). This is the one place that builds
 * Open Word Bible links.
 */
export function owbUrl(ref: string, locale: string, site = OWB_SITE_URL): string {
	const m = /^([1-3]?[A-Z]{2,3})\.(\d+)(?:\.(\d+)(?:-\d+)?)?$/.exec(ref);
	const prefix = locale === 'en' ? '' : `/${locale}`;
	if (!m) return `${site}${prefix}/`;
	return `${site}${prefix}/${m[1].toLowerCase()}/${m[2]}/${m[3] ? `#v${m[3]}` : ''}`;
}

/**
 * The verse an Open Word Bible link points at (owbUrl's reverse), such as
 * "JHN.3.16" for https://openwordbible.org/es/jhn/3/#v16, or null for any
 * other link, or a whole chapter.
 */
export function refFromOwbUrl(href: string, site = OWB_SITE_URL): string | null {
	if (!href.startsWith(site + '/')) return null;
	const m = /^\/(?:[a-z]{2}(?:-[a-z]+)?\/)?([1-3]?[a-z]{2,3})\/(\d+)\/#v(\d+)$/.exec(href.slice(site.length));
	return m ? `${m[1].toUpperCase()}.${m[2]}.${m[3]}` : null;
}
