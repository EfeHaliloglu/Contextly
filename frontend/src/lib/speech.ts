/** Read English aloud with the browser's own voices (Web Speech API). No network, no cost. */

export function canSpeak(): boolean {
	return typeof window !== 'undefined' && 'speechSynthesis' in window;
}

function englishVoice(): SpeechSynthesisVoice | undefined {
	const voices = speechSynthesis.getVoices();
	return (
		voices.find((v) => v.lang === 'en-GB' && v.localService) ??
		voices.find((v) => v.lang === 'en-US' && v.localService) ??
		voices.find((v) => v.lang.startsWith('en'))
	);
}

export function speak(text: string, rate: 0.8 | 1 = 1): void {
	if (!canSpeak()) return;
	speechSynthesis.cancel();
	const utterance = new SpeechSynthesisUtterance(text.replaceAll('___', 'blank'));
	utterance.lang = 'en-GB';
	utterance.rate = rate;
	const voice = englishVoice();
	if (voice) utterance.voice = voice;
	speechSynthesis.speak(utterance);
}

/** Read several lines as one passage (blanks are read as "blank"). */
export function speakLines(lines: string[], rate: 0.8 | 1 = 1): void {
	speak(lines.filter(Boolean).join(' '), rate);
}

export function stopSpeaking(): void {
	if (canSpeak()) speechSynthesis.cancel();
}
