/*
 * Evangelia's widget for church websites: https://evangelia.life/churches/
 *
 *   <script src="https://evangelia.life/embed.js" data-widget="question" data-lang="en" async></script>
 *
 * Puts the Question of the week (data-widget="question") or the Testimony of
 * the week (data-widget="testimony") where the tag is, as a lazy iframe.
 * data-lang: any of the site's languages, e.g. es (default en). The widget sizes itself to its card.
 * No cookies and nothing personal; links open evangelia.life in a new tab.
 * Source: frontend/src/lib/embed.ts.
 */
(function () {
	'use strict';
	var HEIGHT_MESSAGE = 'evangelia:embed-height'; // = EMBED_HEIGHT_MESSAGE in $lib/embed
	var WIDGETS = { question: 'Question of the week from Evangelia', testimony: 'Testimony of the week from Evangelia' };
	var LANGS = { en: 1, es: 1, pt: 1, fr: 1, id: 1, sw: 1, hi: 1, zh: 1, ar: 1, fa: 1, tl: 1, ko: 1, ru: 1, ja: 1 };
	var frames = window.__evangeliaFrames || (window.__evangeliaFrames = []);

	function originOf(src) {
		try {
			return new URL(src, location.href).origin;
		} catch (_e) {
			return 'https://evangelia.life';
		}
	}

	function mount(script) {
		script.setAttribute('data-evangelia-mounted', '');
		var widget = script.getAttribute('data-widget') || 'question';
		if (!WIDGETS[widget]) return;
		var origin = originOf(script.src);
		var lang = (script.getAttribute('data-lang') || 'en').toLowerCase();
		if (!LANGS[lang]) lang = 'en';
		var frame = document.createElement('iframe');
		frame.src = origin + (lang === 'en' ? '' : '/' + lang) + '/embed/' + widget + '/';
		frame.title = WIDGETS[widget];
		frame.setAttribute('loading', 'lazy');
		frame.setAttribute('sandbox', 'allow-scripts allow-same-origin allow-popups allow-popups-to-escape-sandbox');
		frame.style.cssText = 'display:block;width:100%;max-width:640px;border:0;background:transparent;height:320px';
		frame.style.colorScheme = 'light dark';
		script.parentNode.insertBefore(frame, script.nextSibling);
		frames.push({ frame: frame, origin: origin });
	}

	var scripts = document.querySelectorAll('script[data-widget]:not([data-evangelia-mounted])');
	for (var i = 0; i < scripts.length; i++) {
		if (/\/embed\.js(\?|#|$)/.test(scripts[i].src)) mount(scripts[i]);
	}

	if (window.__evangeliaListening) return;
	window.__evangeliaListening = true;
	window.addEventListener('message', function (e) {
		var data = e.data;
		if (!data || data.type !== HEIGHT_MESSAGE || typeof data.height !== 'number') return;
		for (var j = 0; j < frames.length; j++) {
			var f = frames[j];
			if (e.source === f.frame.contentWindow && e.origin === f.origin) {
				f.frame.style.height = Math.max(120, Math.min(1200, Math.ceil(data.height))) + 'px';
			}
		}
	});
})();
