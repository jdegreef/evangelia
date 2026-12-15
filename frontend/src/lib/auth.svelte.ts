/**
 * Sign-in through Open Word Bible, the way Logia does it.
 *
 * 1. "Sign in" sends the reader to openwordbible.org/handoff/?site=evangelia&to=<page>,
 *    where they sign in (email, password, Google or passkey) and agree to continue.
 * 2. Open Word Bible sends them back to /signed-in/#code=…&to=… with a single-use
 *    code that lasts five minutes.
 * 3. /signed-in/ trades the code for an Open Word Bible API token
 *    (POST /api/auth/handoff/redeem) and keeps it in localStorage.
 * 4. Calls to Evangelia's API send it as a Bearer token; the API checks it with
 *    Open Word Bible (backend/accounts/authentication.py).
 *
 * Open Word Bible must list "evangelia" in its PARTNER_SITES for step 1 to work.
 */
import { OWB_API_URL, OWB_SITE_URL } from './config';

export { readHandoff } from './handoff';

const KEY = 'evangelia_token';
const USER_KEY = 'evangelia_user';

export interface SignedInUser {
	email: string;
	display_name: string;
}

export const auth = $state<{ token: string | null; user: SignedInUser | null }>({ token: null, user: null });

export function restore() {
	if (typeof localStorage === 'undefined') return;
	auth.token = localStorage.getItem(KEY);
	const user = localStorage.getItem(USER_KEY);
	auth.user = user ? (JSON.parse(user) as SignedInUser) : null;
}

export function signInUrl(returnTo: string) {
	return `${OWB_SITE_URL}/handoff/?site=evangelia&to=${encodeURIComponent(returnTo)}`;
}

export async function redeem(code: string): Promise<boolean> {
	const response = await fetch(`${OWB_API_URL}/api/auth/handoff/redeem`, {
		method: 'POST',
		headers: { 'Content-Type': 'application/json' },
		body: JSON.stringify({ code })
	});
	if (!response.ok) return false;
	const data = (await response.json()) as { token: string; user: SignedInUser };
	localStorage.setItem(KEY, data.token);
	localStorage.setItem(USER_KEY, JSON.stringify({ email: data.user.email, display_name: data.user.display_name }));
	restore();
	return true;
}

export function signOut() {
	localStorage.removeItem(KEY);
	localStorage.removeItem(USER_KEY);
	auth.token = null;
	auth.user = null;
}
