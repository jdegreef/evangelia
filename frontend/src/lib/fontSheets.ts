import ar from './fonts/ar.css?url';
import hi from './fonts/hi.css?url';
import ru from './fonts/ru.css?url';

/**
 * The faces a language's script needs beyond the house faces (Fraunces,
 * Hanken Grotesk, Gentium Book Plus), by locale. The root layout links the
 * page's own sheet in <head>, so a prerendered page has them before first
 * paint, and no other language's pages carry their @font-face rules. The
 * stacks in app.css name every family: where a sheet isn't linked, the
 * browser skips the family. A language written in Latin letters needs none.
 */
export const SCRIPT_FONTS: Readonly<Record<string, string>> = { hi, ar, fa: ar, ru };
