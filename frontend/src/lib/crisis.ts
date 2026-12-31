/**
 * Help for someone in danger: the phone lines on /help/, the words that bring
 * the help panel up in search, and the pages that carry it. docs/crisis-help.md
 * says where each number was confirmed and when to check them again.
 *
 * Only a line confirmed at its own or its government's site is listed. Every
 * other country goes through Find A Helpline, which checks its own listings.
 */
import type { Locale } from './paraglide/runtime';

/** When every number below was last checked (docs/crisis-help.md). */
export const LINES_CHECKED = '2026-12-31';

export interface CrisisLine {
	/** ISO country code; the page writes its name in the reader's language. */
	country: string;
	name: string;
	/** As people write it. */
	number: string;
	/** For a tel: link, when it isn't simply the number's digits. */
	dial?: string;
	extension?: string;
	/** Confirmed open day and night. */
	allDay?: boolean;
	/** Who to call when a line that keeps hours is closed. */
	otherwise?: string;
	/** Site languages this line comes first for. */
	first: Locale[];
}

export const CRISIS_LINES: CrisisLine[] = [
	{ country: 'US', name: '988 Suicide & Crisis Lifeline', number: '988', allDay: true, first: ['en', 'es'] },
	{ country: 'CA', name: '9-8-8 Suicide Crisis Helpline', number: '988', allDay: true, first: ['en', 'fr'] },
	{ country: 'GB', name: 'Samaritans', number: '116 123', allDay: true, first: ['en'] },
	{ country: 'CR', name: 'Línea Aquí Estoy', number: '800 273 7869', otherwise: '911', first: ['es'] },
	{ country: 'MX', name: 'Línea de la Vida', number: '800 911 2000', allDay: true, first: ['es'] },
	{ country: 'ES', name: 'Línea 024', number: '024', allDay: true, first: ['es'] },
	{ country: 'BR', name: 'CVV', number: '188', allDay: true, first: ['pt'] },
	{ country: 'FR', name: '3114', number: '3114', allDay: true, first: ['fr'] },
	{ country: 'IN', name: 'Tele-MANAS', number: '14416', allDay: true, first: ['hi', 'en'] },
	{ country: 'PH', name: 'NCMH Crisis Hotline', number: '1553', first: ['tl'] },
	{ country: 'ID', name: 'Healing119', number: '119', dial: '119,8', extension: '8', allDay: true, first: ['id'] },
	{ country: 'JP', name: 'よりそいホットライン', number: '0120-279-338', allDay: true, first: ['ja'] },
	{ country: 'KR', name: '자살예방 상담전화', number: '109', allDay: true, first: ['ko'] },
	{ country: 'CN', name: '心理援助热线', number: '12356', first: ['zh'] }
];

/** The lines, those for the reader's language first. */
export const linesFor = (locale: Locale): CrisisLine[] => [
	...CRISIS_LINES.filter((l) => l.first.includes(locale)),
	...CRISIS_LINES.filter((l) => !l.first.includes(locale))
];

export const telHref = (line: CrisisLine) => `tel:${line.dial ?? line.number.replace(/\D/g, '')}`;

/** Find A Helpline, in the reader's language where it has it. */
const DIRECTORY: Partial<Record<Locale, string>> = { es: 'es-419', pt: 'pt-BR', fr: 'fr-FR', ja: 'ja-JP', ru: 'ru-RU' };
export const directoryUrl = (locale: Locale) =>
	`https://findahelpline.com${DIRECTORY[locale] ? `/${DIRECTORY[locale]}` : ''}`;

/** Lower case, without accents, points or punctuation, one space between words. */
const fold = (text: string) =>
	text
		.normalize('NFD')
		.replace(/['’]/g, '')
		.replace(/\p{M}/gu, '')
		.toLowerCase()
		.replace(/[^\p{L}\p{N}]+/gu, ' ')
		.trim();

// What people in danger type, in any of the site's languages: a reader may
// search in their own language on any version of the site. Matched anywhere in
// the search; showing the panel when it isn't needed costs nothing.
const WORDS = [
	// English, with its commonest misspellings
	'suicid', 'sucid', 'suicde', 'suisid', 'kill myself', 'killing myself', 'end my life', 'ending my life', 'end it all',
	'take my life', 'want to die', 'wanna die', 'wish i was dead', 'better off dead', 'dont want to live',
	'no reason to live', 'self harm', 'selfharm', 'hurt myself', 'harm myself', 'cut myself', 'cutting myself',
	// Spanish
	'matarme', 'quitarme la vida', 'acabar con mi vida', 'quiero morir', 'no quiero vivir', 'hacerme daño', 'autolesi',
	// Portuguese
	'me matar', 'tirar minha vida', 'tirar a minha vida', 'acabar com minha vida', 'quero morrer', 'não quero viver', 'me machucar', 'automutila',
	// French
	'me tuer', 'mettre fin à mes jours', 'envie de mourir', 'veux mourir', 'me faire du mal', 'automutil', 'plus envie de vivre',
	// Indonesian, Swahili, Tagalog
	'bunuh diri', 'ingin mati', 'mau mati', 'mengakhiri hidup', 'menyakiti diri',
	'kujiua', 'nataka kufa', 'kujidhuru',
	'magpakamatay', 'pagpapakamatay', 'kong mamatay', 'ko nang mamatay', 'saktan ang sarili',
	// Hindi, Chinese, Japanese, Korean
	'आत्महत्या', 'खुदकुशी', 'मरना चाहता', 'मरना चाहती', 'जीना नहीं चाहता', 'जीना नहीं चाहती',
	'自杀', '自殺', '想死', '不想活', '轻生', '自残',
	'死にたい', '消えたい', '自傷',
	'자살', '죽고 싶', '죽고싶', '자해', '살기 싫',
	// Russian, Arabic, Farsi
	'самоубий', 'суицид', 'покончить с собой', 'убить себя', 'хочу умереть', 'не хочу жить',
	'انتحار', 'انتحر', 'أريد أن أموت', 'أقتل نفسي', 'إنهاء حياتي', 'إيذاء نفسي',
	'خودکشی', 'خودزنی', 'می‌خواهم بمیرم', 'نمی‌خواهم زنده'
].map(fold);

/** Whether a search or a question sounds like someone in danger. */
export function soundsLikeCrisis(text: string): boolean {
	const said = fold(text);
	return WORDS.some((w) => said.includes(w));
}

/** Pages whose readers may be in danger, which carry the help panel. */
const HELP_PAGES = {
	questions: ['depression', 'anxiety', 'grief', 'loneliness', 'shame', 'addiction', 'unforgivable-sin', 'divorce'],
	resources: ['anxiety', 'fear', 'grief', 'hope', 'talking-with-someone-grieving-or-ill'],
	plans: ['psalms-for-hard-days', 'peace-for-anxious-hearts']
};
export const showsHelp = (kind: keyof typeof HELP_PAGES, slug: string) => HELP_PAGES[kind].includes(slug);
