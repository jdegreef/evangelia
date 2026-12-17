/**
 * The home page's verse for the day: one short verse a day from this list,
 * the same for every reader on the same date, going round the list in order.
 * The page is prerendered with ROM.1.16; the browser swaps in today's verse,
 * whose words come from the bundled Open Word Bible by reference.
 */

export const DAILY_VERSES = [
	'JHN.3.16', 'PSA.23.1', 'ISA.41.10', 'ROM.8.28', 'PHP.4.6', 'MAT.11.28', 'JER.29.11', 'PRO.3.5',
	'ROM.5.8', 'PSA.46.1', 'JOS.1.9', 'LAM.3.22-23', '2CO.5.17', 'PHP.4.13', 'ISA.40.31', 'JHN.14.6',
	'PSA.34.18', 'MAT.6.33', 'ROM.15.13', '1PE.5.7', 'PSA.119.105', 'EPH.2.8-9', 'JHN.1.12', 'GAL.2.20',
	'PSA.27.1', 'HEB.11.1', 'ROM.6.23', '1JN.1.9', 'MIC.6.8', 'ISA.26.3', 'JHN.10.10', 'PSA.121.1-2',
	'MAT.5.14', 'COL.3.23', '2TI.1.7', 'JHN.14.27', 'ROM.12.2', 'PSA.37.4', 'ISA.43.2', '1CO.13.4',
	'JHN.11.25', 'PSA.139.14', 'ROM.10.9', 'HEB.13.5', 'PSA.103.12', 'MAT.28.20', 'JAS.1.5', 'DEU.31.8',
	'PSA.16.11', '1JN.4.19', 'JHN.8.12', 'ISA.53.5', 'ROM.8.38-39', 'PSA.56.3', 'EPH.3.20', 'NAM.1.7',
	'JHN.15.5', 'PSA.62.1', '2CO.12.9', 'ROM.1.16', 'MAT.5.4', 'ZEP.3.17', 'PSA.91.1', 'JHN.6.35',
	'1TH.5.16-18', 'PSA.118.24', 'COL.3.13', 'HEB.4.16', 'ISA.9.6', 'ROM.3.23-24', 'PSA.4.8', 'JHN.16.33',
	'1PE.3.15', 'MAT.5.16', 'PSA.30.5', 'GAL.6.9', 'ISA.1.18', '1JN.4.18', 'JHN.20.29', 'PSA.40.1',
	'ACT.1.8', 'PRO.18.10', 'ROM.12.12', 'PSA.145.18', 'JHN.13.34', 'ISA.55.6', '2CO.4.16', 'PSA.147.3',
	'MAT.7.7', 'EPH.4.32', 'PSA.42.11', '1CO.15.57', 'JHN.3.17', 'ISA.12.2', 'REV.21.4', 'PSA.73.26',
	'LUK.19.10', 'HEB.12.1-2', 'PSA.32.8', 'JAS.4.8', 'ROM.5.1', 'PSA.94.19', 'MRK.10.45', 'ISA.40.8',
	'1JN.3.1', 'PSA.143.8', 'JHN.5.24', 'PHP.1.6', 'PSA.84.11', 'MAT.9.37-38', 'TIT.3.5', 'PSA.18.2',
	'COL.4.6', 'EXO.14.14', 'JHN.14.1', 'PSA.130.5', 'ACT.4.12', 'ROM.8.1', 'PSA.86.5', 'MAT.16.26'
] as const;

const DAY_MS = 86_400_000;

/** The verse for a local date written YYYY-MM-DD. */
export function verseFor(iso: string): string {
	const days = Math.floor(Date.parse(`${iso}T00:00:00Z`) / DAY_MS);
	const n = DAILY_VERSES.length;
	return DAILY_VERSES[((days % n) + n) % n];
}
