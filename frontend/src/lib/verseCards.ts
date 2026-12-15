/**
 * Print-and-cut verse cards (/share/verse-cards/), as Take Root's printable
 * cards: the verses most used when sharing the gospel, eight to an A4 or
 * Letter sheet, to hand to a friend or keep in a wallet.
 */

export const CARD_REFS = [
  "JHN.3.16",
  "ROM.3.23",
  "ROM.6.23",
  "ROM.5.8",
  "EPH.2.8-9",
  "ROM.10.9",
  "JHN.14.6",
  "JHN.1.12",
  "2CO.5.17",
  "1JN.5.13",
  "MAT.11.28",
  "1PE.3.15",
] as const;

export const PER_SHEET = 8;

/** Split the chosen cards into printed sheets of eight. */
export function sheets<T>(cards: T[]): T[][] {
  const out: T[][] = [];
  for (let i = 0; i < cards.length; i += PER_SHEET)
    out.push(cards.slice(i, i + PER_SHEET));
  return out;
}
