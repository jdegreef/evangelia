"""Finding Scripture from what someone types into site search.

Two things: a reference written the way people write it ("John 3:16",
"juan 3:16-18", "JHN.3.16", "Romans 8") and the verses that contain every word
of a query ("love your enemies").
"""

import re
import unicodedata
from functools import cache

from . import bible

NAMES = {
    "en": "Genesis|Exodus|Leviticus|Numbers|Deuteronomy|Joshua|Judges|Ruth|1 Samuel|2 Samuel|1 Kings|2 Kings|1 Chronicles|2 Chronicles|Ezra|Nehemiah|Esther|Job|Psalm|Proverbs|Ecclesiastes|Song of Songs|Isaiah|Jeremiah|Lamentations|Ezekiel|Daniel|Hosea|Joel|Amos|Obadiah|Jonah|Micah|Nahum|Habakkuk|Zephaniah|Haggai|Zechariah|Malachi|Matthew|Mark|Luke|John|Acts|Romans|1 Corinthians|2 Corinthians|Galatians|Ephesians|Philippians|Colossians|1 Thessalonians|2 Thessalonians|1 Timothy|2 Timothy|Titus|Philemon|Hebrews|James|1 Peter|2 Peter|1 John|2 John|3 John|Jude|Revelation",
    "es": "Génesis|Éxodo|Levítico|Números|Deuteronomio|Josué|Jueces|Rut|1 Samuel|2 Samuel|1 Reyes|2 Reyes|1 Crónicas|2 Crónicas|Esdras|Nehemías|Ester|Job|Salmo|Proverbios|Eclesiastés|Cantares|Isaías|Jeremías|Lamentaciones|Ezequiel|Daniel|Oseas|Joel|Amós|Abdías|Jonás|Miqueas|Nahúm|Habacuc|Sofonías|Hageo|Zacarías|Malaquías|Mateo|Marcos|Lucas|Juan|Hechos|Romanos|1 Corintios|2 Corintios|Gálatas|Efesios|Filipenses|Colosenses|1 Tesalonicenses|2 Tesalonicenses|1 Timoteo|2 Timoteo|Tito|Filemón|Hebreos|Santiago|1 Pedro|2 Pedro|1 Juan|2 Juan|3 Juan|Judas|Apocalipsis",
    "pt": "Gênesis|Êxodo|Levítico|Números|Deuteronômio|Josué|Juízes|Rute|1 Samuel|2 Samuel|1 Reis|2 Reis|1 Crônicas|2 Crônicas|Esdras|Neemias|Ester|Jó|Salmo|Provérbios|Eclesiastes|Cântico dos Cânticos|Isaías|Jeremias|Lamentações|Ezequiel|Daniel|Oseias|Joel|Amós|Obadias|Jonas|Miqueias|Naum|Habacuque|Sofonias|Ageu|Zacarias|Malaquias|Mateus|Marcos|Lucas|João|Atos|Romanos|1 Coríntios|2 Coríntios|Gálatas|Efésios|Filipenses|Colossenses|1 Tessalonicenses|2 Tessalonicenses|1 Timóteo|2 Timóteo|Tito|Filemom|Hebreus|Tiago|1 Pedro|2 Pedro|1 João|2 João|3 João|Judas|Apocalipse",
    "fr": "Genèse|Exode|Lévitique|Nombres|Deutéronome|Josué|Juges|Ruth|1 Samuel|2 Samuel|1 Rois|2 Rois|1 Chroniques|2 Chroniques|Esdras|Néhémie|Esther|Job|Psaume|Proverbes|Ecclésiaste|Cantique des cantiques|Ésaïe|Jérémie|Lamentations|Ézéchiel|Daniel|Osée|Joël|Amos|Abdias|Jonas|Michée|Nahoum|Habacuc|Sophonie|Aggée|Zacharie|Malachie|Matthieu|Marc|Luc|Jean|Actes|Romains|1 Corinthiens|2 Corinthiens|Galates|Éphésiens|Philippiens|Colossiens|1 Thessaloniciens|2 Thessaloniciens|1 Timothée|2 Timothée|Tite|Philémon|Hébreux|Jacques|1 Pierre|2 Pierre|1 Jean|2 Jean|3 Jean|Jude|Apocalypse",
    "id": "Kejadian|Keluaran|Imamat|Bilangan|Ulangan|Yosua|Hakim-hakim|Rut|1 Samuel|2 Samuel|1 Raja-raja|2 Raja-raja|1 Tawarikh|2 Tawarikh|Ezra|Nehemia|Ester|Ayub|Mazmur|Amsal|Pengkhotbah|Kidung Agung|Yesaya|Yeremia|Ratapan|Yehezkiel|Daniel|Hosea|Yoel|Amos|Obaja|Yunus|Mikha|Nahum|Habakuk|Zefanya|Hagai|Zakharia|Maleakhi|Matius|Markus|Lukas|Yohanes|Kisah Para Rasul|Roma|1 Korintus|2 Korintus|Galatia|Efesus|Filipi|Kolose|1 Tesalonika|2 Tesalonika|1 Timotius|2 Timotius|Titus|Filemon|Ibrani|Yakobus|1 Petrus|2 Petrus|1 Yohanes|2 Yohanes|3 Yohanes|Yudas|Wahyu",
    "sw": "Mwanzo|Kutoka|Mambo ya Walawi|Hesabu|Kumbukumbu la Torati|Yoshua|Waamuzi|Ruthu|1 Samweli|2 Samweli|1 Wafalme|2 Wafalme|1 Mambo ya Nyakati|2 Mambo ya Nyakati|Ezra|Nehemia|Esta|Ayubu|Zaburi|Mithali|Mhubiri|Wimbo Ulio Bora|Isaya|Yeremia|Maombolezo|Ezekieli|Danieli|Hosea|Yoeli|Amosi|Obadia|Yona|Mika|Nahumu|Habakuki|Sefania|Hagai|Zekaria|Malaki|Mathayo|Marko|Luka|Yohana|Matendo|Warumi|1 Wakorintho|2 Wakorintho|Wagalatia|Waefeso|Wafilipi|Wakolosai|1 Wathesalonike|2 Wathesalonike|1 Timotheo|2 Timotheo|Tito|Filemoni|Waebrania|Yakobo|1 Petro|2 Petro|1 Yohana|2 Yohana|3 Yohana|Yuda|Ufunuo",
    "hi": "उत्पत्ति|निर्गमन|लैव्यव्यवस्था|गिनती|व्यवस्थाविवरण|यहोशू|न्यायियों|रूत|1 शमूएल|2 शमूएल|1 राजा|2 राजा|1 इतिहास|2 इतिहास|एज्रा|नहेम्याह|एस्तेर|अय्यूब|भजन|नीतिवचन|सभोपदेशक|श्रेष्ठगीत|यशायाह|यिर्मयाह|विलापगीत|यहेजकेल|दानिय्येल|होशे|योएल|आमोस|ओबद्याह|योना|मीका|नहूम|हबक्कूक|सपन्याह|हाग्गै|जकर्याह|मलाकी|मत्ती|मरकुस|लूका|यूहन्ना|प्रेरितों के काम|रोमियों|1 कुरिन्थियों|2 कुरिन्थियों|गलातियों|इफिसियों|फिलिप्पियों|कुलुस्सियों|1 थिस्सलुनीकियों|2 थिस्सलुनीकियों|1 तीमुथियुस|2 तीमुथियुस|तीतुस|फिलेमोन|इब्रानियों|याकूब|1 पतरस|2 पतरस|1 यूहन्ना|2 यूहन्ना|3 यूहन्ना|यहूदा|प्रकाशितवाक्य",
    "zh": "创世记|出埃及记|利未记|民数记|申命记|约书亚记|士师记|路得记|撒母耳记上|撒母耳记下|列王纪上|列王纪下|历代志上|历代志下|以斯拉记|尼希米记|以斯帖记|约伯记|诗篇|箴言|传道书|雅歌|以赛亚书|耶利米书|耶利米哀歌|以西结书|但以理书|何西阿书|约珥书|阿摩司书|俄巴底亚书|约拿书|弥迦书|那鸿书|哈巴谷书|西番雅书|哈该书|撒迦利亚书|玛拉基书|马太福音|马可福音|路加福音|约翰福音|使徒行传|罗马书|哥林多前书|哥林多后书|加拉太书|以弗所书|腓立比书|歌罗西书|帖撒罗尼迦前书|帖撒罗尼迦后书|提摩太前书|提摩太后书|提多书|腓利门书|希伯来书|雅各书|彼得前书|彼得后书|约翰一书|约翰二书|约翰三书|犹大书|启示录",
    "ar": "التكوين|الخروج|اللاويين|العدد|التثنية|يشوع|القضاة|راعوث|صموئيل الأول|صموئيل الثاني|الملوك الأول|الملوك الثاني|أخبار الأيام الأول|أخبار الأيام الثاني|عزرا|نحميا|أستير|أيوب|مزمور|الأمثال|الجامعة|نشيد الأنشاد|إشعياء|إرميا|مراثي إرميا|حزقيال|دانيال|هوشع|يوئيل|عاموس|عوبديا|يونان|ميخا|ناحوم|حبقوق|صفنيا|حجي|زكريا|ملاخي|متى|مرقس|لوقا|يوحنا|أعمال الرسل|رومية|كورنثوس الأولى|كورنثوس الثانية|غلاطية|أفسس|فيلبي|كولوسي|تسالونيكي الأولى|تسالونيكي الثانية|تيموثاوس الأولى|تيموثاوس الثانية|تيطس|فليمون|العبرانيين|يعقوب|بطرس الأولى|بطرس الثانية|يوحنا الأولى|يوحنا الثانية|يوحنا الثالثة|يهوذا|الرؤيا",
    "fa": "پیدایش|خروج|لاویان|اعداد|تثنیه|یوشع|داوران|روت|اول سموئیل|دوم سموئیل|اول پادشاهان|دوم پادشاهان|اول تواریخ|دوم تواریخ|عزرا|نحمیا|استر|ایوب|مزمور|امثال|جامعه|غزل غزل‌ها|اشعیا|ارمیا|مراثی|حزقیال|دانیال|هوشع|یوئیل|عاموس|عوبدیا|یونس|میکا|ناحوم|حبقوق|صفنیا|حجی|زکریا|ملاکی|متی|مرقس|لوقا|یوحنا|اعمال رسولان|رومیان|اول قرنتیان|دوم قرنتیان|غلاطیان|افسسیان|فیلیپیان|کولسیان|اول تسالونیکیان|دوم تسالونیکیان|اول تیموتائوس|دوم تیموتائوس|تیتوس|فلیمون|عبرانیان|یعقوب|اول پطرس|دوم پطرس|اول یوحنا|دوم یوحنا|سوم یوحنا|یهودا|مکاشفه",
    "tl": "Genesis|Exodo|Levitico|Mga Bilang|Deuteronomio|Josue|Mga Hukom|Ruth|1 Samuel|2 Samuel|1 Mga Hari|2 Mga Hari|1 Cronica|2 Cronica|Ezra|Nehemias|Ester|Job|Awit|Mga Kawikaan|Mangangaral|Awit ng mga Awit|Isaias|Jeremias|Mga Panaghoy|Ezekiel|Daniel|Oseas|Joel|Amos|Obadias|Jonas|Mikas|Nahum|Habakuk|Zefanias|Hagai|Zacarias|Malakias|Mateo|Marcos|Lucas|Juan|Mga Gawa|Mga Taga-Roma|1 Mga Taga-Corinto|2 Mga Taga-Corinto|Mga Taga-Galacia|Mga Taga-Efeso|Mga Taga-Filipos|Mga Taga-Colosas|1 Mga Taga-Tesalonica|2 Mga Taga-Tesalonica|1 Timoteo|2 Timoteo|Tito|Filemon|Mga Hebreo|Santiago|1 Pedro|2 Pedro|1 Juan|2 Juan|3 Juan|Judas|Pahayag",
    "ko": "창세기|출애굽기|레위기|민수기|신명기|여호수아|사사기|룻기|사무엘상|사무엘하|열왕기상|열왕기하|역대상|역대하|에스라|느헤미야|에스더|욥기|시편|잠언|전도서|아가|이사야|예레미야|예레미야애가|에스겔|다니엘|호세아|요엘|아모스|오바댜|요나|미가|나훔|하박국|스바냐|학개|스가랴|말라기|마태복음|마가복음|누가복음|요한복음|사도행전|로마서|고린도전서|고린도후서|갈라디아서|에베소서|빌립보서|골로새서|데살로니가전서|데살로니가후서|디모데전서|디모데후서|디도서|빌레몬서|히브리서|야고보서|베드로전서|베드로후서|요한일서|요한이서|요한삼서|유다서|요한계시록",
    "ru": "Бытие|Исход|Левит|Числа|Второзаконие|Иисус Навин|Судьи|Руфь|1 Самуила|2 Самуила|1 Царей|2 Царей|1 Летопись|2 Летопись|Ездра|Неемия|Есфирь|Иов|Псалом|Притчи|Екклесиаст|Песнь песней|Исаия|Иеремия|Плач Иеремии|Иезекииль|Даниил|Осия|Иоиль|Амос|Авдий|Иона|Михей|Наум|Аввакум|Софония|Аггей|Захария|Малахия|От Матфея|От Марка|От Луки|От Иоанна|Деяния|Римлянам|1 Коринфянам|2 Коринфянам|Галатам|Ефесянам|Филиппийцам|Колоссянам|1 Фессалоникийцам|2 Фессалоникийцам|1 Тимофею|2 Тимофею|Титу|Филимону|Евреям|Иакова|1 Петра|2 Петра|1 Иоанна|2 Иоанна|3 Иоанна|Иуды|Откровение",
    "ja": "創世記|出エジプト記|レビ記|民数記|申命記|ヨシュア記|士師記|ルツ記|サムエル記上|サムエル記下|列王記上|列王記下|歴代誌上|歴代誌下|エズラ記|ネヘミヤ記|エステル記|ヨブ記|詩編|箴言|コヘレトの言葉|雅歌|イザヤ書|エレミヤ書|哀歌|エゼキエル書|ダニエル書|ホセア書|ヨエル書|アモス書|オバデヤ書|ヨナ書|ミカ書|ナホム書|ハバクク書|ゼファニヤ書|ハガイ書|ゼカリヤ書|マラキ書|マタイによる福音書|マルコによる福音書|ルカによる福音書|ヨハネによる福音書|使徒言行録|ローマの信徒への手紙|コリントの信徒への手紙一|コリントの信徒への手紙二|ガラテヤの信徒への手紙|エフェソの信徒への手紙|フィリピの信徒への手紙|コロサイの信徒への手紙|テサロニケの信徒への手紙一|テサロニケの信徒への手紙二|テモテへの手紙一|テモテへの手紙二|テトスへの手紙|フィレモンへの手紙|ヘブライ人への手紙|ヤコブの手紙|ペトロの手紙一|ペトロの手紙二|ヨハネの手紙一|ヨハネの手紙二|ヨハネの手紙三|ユダの手紙|ヨハネの黙示録",
}
# Other names people commonly type.
ALIASES = {
    "psalms": "PSA",
    "salmos": "PSA",
    "song of solomon": "SNG",
    "cantar de los cantares": "SNG",
    "canticos": "SNG",
    "cantares de salomao": "SNG",
    "atos dos apostolos": "ACT",
    "revelations": "REV",
}
SPOKEN = re.compile(
    r"^(?P<book>[1-3]?\s*[^\d\s][^\d]*?)\s*(?P<chapter>\d{1,3})"
    r"(?:\s*[:.,]\s*(?P<first>\d{1,3})(?:\s*[-–]\s*(?P<last>\d{1,3}))?)?$"
)
MAX_VERSES = 5


def fold(text: str) -> str:
    """Lowercase without accents, so "génesis" and "Genesis" match."""
    text = unicodedata.normalize("NFKD", text.lower())
    return "".join(c for c in text if not unicodedata.combining(c))


@cache
def _book_codes() -> dict[str, str]:
    codes = {fold(name): code for name, code in ALIASES.items()}
    for names in NAMES.values():
        for code, name in zip(bible.BOOK_CODES, names.split("|"), strict=True):
            codes[fold(name)] = code
            codes[fold(name).replace(" ", "")] = code
    for code in bible.BOOK_CODES:
        codes[code.lower()] = code
    return codes


def reference(query: str) -> str | None:
    """The USFM reference a query names, e.g. "John 3:16" → "JHN.3.16", else None."""
    text = query.strip()
    try:
        bible.parse(text.upper())
        return text.upper()
    except bible.BadReference:
        pass
    m = SPOKEN.match(fold(text))
    if not m:
        return None
    code = _book_codes().get(re.sub(r"\s+", " ", m["book"]).strip())
    if code is None:
        return None
    ref = f"{code}.{int(m['chapter'])}"
    if m["first"]:
        ref += f".{int(m['first'])}"
        if m["last"] and int(m["last"]) > int(m["first"]):
            ref += f"-{int(m['last'])}"
    return ref


@cache
def _folded_verses(language: str) -> list[tuple[str, str]]:
    return [
        (vid, fold(text)) for vid, text in bible.edition(language)["verses"].items()
    ]


def _ref_of(vid: str) -> str:
    n = int(vid)
    return f"{bible.BOOK_CODES[n // 1_000_000 - 1]}.{n // 1000 % 1000}.{n % 1000}"


def verses(query: str, language: str, limit: int = MAX_VERSES) -> list[dict]:
    """Verses with the query's words: the exact phrase first, then every word anywhere."""
    words = re.findall(r"\w+", fold(query))
    if not words or sum(len(w) for w in words) < 3:
        return []
    phrase = re.compile(r"\b" + r"\W+".join(re.escape(w) for w in words) + r"\b")
    patterns = [re.compile(rf"\b{re.escape(w)}\b") for w in words]
    exact, loose = [], []
    for vid, folded in _folded_verses(language):
        if phrase.search(folded):
            exact.append(vid)
            if len(exact) == limit:
                break
        elif len(loose) < limit and all(p.search(folded) for p in patterns):
            loose.append(vid)
    text = bible.edition(language)["verses"]
    return [{"ref": _ref_of(v), "text": text[v]} for v in (exact + loose)[:limit]]


def find(query: str, language: str) -> dict:
    """{passage: the passage the query names or None, verses: verses that match its words}."""
    if language not in bible.languages():
        return {"passage": None, "verses": []}
    ref = reference(query)
    if ref:
        try:
            passage = bible.passage(ref, language)
        except bible.BadReference:
            passage = None
        else:
            return {"passage": passage, "verses": []}
    return {"passage": None, "verses": verses(query, language)}
