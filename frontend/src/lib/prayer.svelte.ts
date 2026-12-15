/**
 * "Pray for three friends": the people a reader is praying will come to
 * faith, kept on this device only (localStorage), with a calendar reminder
 * that needs no server, as Ochorus's prayer reminders
 * (ochorus/frontend/src/lib/prayerRemind.ts): a repeating event (.ics) the
 * reader adds once, which then reminds them on every device their calendar
 * reaches. Names never leave the device, except inside the reminder file
 * the reader downloads.
 */

export interface PrayerName {
	id: string;
	name: string;
	note: string;
	added: string;
	/** When the reader marked a prayer answered (they came to faith, or another answer). */
	answered: string | null;
}

const KEY = 'evangelia.prayer';
export const NAME_MAX = 60;
export const NOTE_MAX = 200;

export const prayer = $state<{ names: PrayerName[]; loaded: boolean }>({ names: [], loaded: false });

export function parsePrayer(raw: string | null): PrayerName[] {
	try {
		const list = JSON.parse(raw ?? '[]');
		if (!Array.isArray(list)) return [];
		return list
			.filter((p) => p && typeof p.id === 'string' && typeof p.name === 'string' && p.name.trim())
			.map((p) => ({
				id: p.id,
				name: String(p.name).slice(0, NAME_MAX),
				note: typeof p.note === 'string' ? p.note.slice(0, NOTE_MAX) : '',
				added: typeof p.added === 'string' ? p.added : '',
				answered: typeof p.answered === 'string' ? p.answered : null
			}));
	} catch {
		return [];
	}
}

export function loadPrayer() {
	if (prayer.loaded || typeof localStorage === 'undefined') return;
	try {
		prayer.names = parsePrayer(localStorage.getItem(KEY));
	} catch {
		prayer.names = [];
	}
	prayer.loaded = true;
}

function store() {
	try {
		localStorage.setItem(KEY, JSON.stringify(prayer.names));
	} catch {
		/* private mode: the list lasts this visit */
	}
}

export function addName(name: string, note: string) {
	const clean = name.trim().slice(0, NAME_MAX);
	if (!clean) return;
	const id = typeof crypto !== 'undefined' && 'randomUUID' in crypto ? crypto.randomUUID() : String(Date.now());
	prayer.names = [
		...prayer.names,
		{ id, name: clean, note: note.trim().slice(0, NOTE_MAX), added: new Date().toISOString(), answered: null }
	];
	store();
}

export function removeName(id: string) {
	prayer.names = prayer.names.filter((p) => p.id !== id);
	store();
}

export function toggleAnswered(id: string) {
	prayer.names = prayer.names.map((p) =>
		p.id === id ? { ...p, answered: p.answered ? null : new Date().toISOString() } : p
	);
	store();
}

export type Rhythm = 'daily' | 'weekly';

/** Escape text for an iCalendar property (RFC 5545 §3.3.11). */
const ics = (s: string) => s.replace(/\\/g, '\\\\').replace(/;/g, '\;').replace(/,/g, '\\,').replace(/\r?\n/g, '\\n');

/** Fold lines longer than 75 octets (RFC 5545 §3.1). */
function fold(line: string): string {
	const bytes = new TextEncoder().encode(line);
	if (bytes.length <= 75) return line;
	const out: string[] = [];
	let current = '';
	let size = 0;
	for (const ch of line) {
		const n = new TextEncoder().encode(ch).length;
		if (size + n > (out.length ? 74 : 75)) {
			out.push(current);
			current = '';
			size = 0;
		}
		current += ch;
		size += n;
	}
	out.push(current);
	return out.join('\r\n ');
}

/**
 * A repeating reminder to pray: one event at `time` (HH:MM, the reader's
 * local time, floating) from `start` (YYYY-MM-DD), every day or every week.
 */
export function reminderIcs(opts: {
	title: string;
	description: string;
	url: string;
	start: string;
	time: string;
	rhythm: Rhythm;
	uid: string;
	stamp: Date;
}): string {
	const date = opts.start.replace(/-/g, '');
	const time = opts.time.replace(':', '') + '00';
	const stamp = opts.stamp.toISOString().replace(/[-:]/g, '').replace(/\.\d+/, '');
	const lines = [
		'BEGIN:VCALENDAR',
		'VERSION:2.0',
		'PRODID:-//Evangelia//Prayer reminder//EN',
		'CALSCALE:GREGORIAN',
		'BEGIN:VEVENT',
		`UID:${opts.uid}@evangelia.life`,
		`DTSTAMP:${stamp}`,
		`DTSTART:${date}T${time}`,
		'DURATION:PT10M',
		`RRULE:FREQ=${opts.rhythm === 'daily' ? 'DAILY' : 'WEEKLY'}`,
		`SUMMARY:${ics(opts.title)}`,
		`DESCRIPTION:${ics(opts.description)}`,
		`URL:${opts.url}`,
		'BEGIN:VALARM',
		'ACTION:DISPLAY',
		`DESCRIPTION:${ics(opts.title)}`,
		'TRIGGER:PT0M',
		'END:VALARM',
		'END:VEVENT',
		'END:VCALENDAR'
	];
	return lines.map(fold).join('\r\n') + '\r\n';
}
