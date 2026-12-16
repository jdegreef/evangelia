// Runs before `vite build`. The site is prerendered from the API, and a page
// whose fetch fails is written empty ("Nothing here yet") rather than failing
// the build. So on Render, before building, wait until the API answers with
// content, and fail the build if it never does: Render then keeps the last
// good deploy live instead of publishing empty pages. docs/deploy.md.
//
// Only runs where the API is required: on Render (RENDER is set there) or
// with REQUIRE_API=1. CI and local builds without an API skip it.

const required = process.env.RENDER || process.env.REQUIRE_API === '1';
if (!required) {
	console.log('check-api: skipped (not on Render; set REQUIRE_API=1 to run it)');
	process.exit(0);
}

const base = (process.env.PUBLIC_API_BASE_URL || '').replace(/\/+$/, '');
if (!base || /localhost|127\.0\.0\.1/.test(base)) {
	console.error(`check-api: PUBLIC_API_BASE_URL is "${base}"; set it to the live API.`);
	process.exit(1);
}

// The apologetics library is always seeded by the API's release command.
const probe = `${base}/api/apologetics/questions/?language=en`;
const attempts = Number(process.env.CHECK_API_ATTEMPTS || 20);
const waitMs = Number(process.env.CHECK_API_WAIT_MS || 15000);

for (let i = 1; i <= attempts; i++) {
	let problem;
	try {
		const response = await fetch(probe, { signal: AbortSignal.timeout(20000) });
		if (!response.ok) problem = `HTTP ${response.status}`;
		else {
			const data = await response.json();
			const count = data?.results?.length ?? 0;
			if (count > 0) {
				console.log(`check-api: ${base} is up with ${count} questions.`);
				process.exit(0);
			}
			problem = 'no published content yet';
		}
	} catch (error) {
		problem = error?.cause?.code || error?.message || String(error);
	}
	console.log(`check-api: ${probe}: ${problem} (attempt ${i}/${attempts})`);
	if (i < attempts) await new Promise((resolve) => setTimeout(resolve, waitMs));
}

console.error(
	`check-api: the API at ${base} never answered with content, so the build stops here` +
		' rather than publish empty pages. Check its DNS record, its custom domain on Render' +
		' and its latest deploy (docs/deploy.md, "When the site shows no content").'
);
process.exit(1);
