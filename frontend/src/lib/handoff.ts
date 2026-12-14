/** The code and return path from /signed-in/'s #fragment. */
export function readHandoff(hash: string): { code: string; to: string } | null {
	const params = new URLSearchParams(hash.replace(/^#/, ''));
	const code = params.get('code');
	const to = params.get('to') || '/';
	// Only paths on this site: never an absolute or protocol-relative URL.
	const safe = to.startsWith('/') && !to.startsWith('//') ? to : '/';
	return code ? { code, to: safe } : null;
}
