/** Open state for the command palette, so any page or shortcut can open it. */
class Palette {
	open = $state(false);
	toggle(): void {
		this.open = !this.open;
	}
}

export const palette = new Palette();

export type Command = {
	id: string;
	group: 'pages' | 'tests' | 'words' | 'actions';
	label: string;
	hint?: string;
	keywords?: string;
	run: () => void | Promise<void>;
};

/** Ranks commands for a query: label start > word start > anywhere > keywords. */
export function filterCommands(commands: Command[], query: string): Command[] {
	const q = query.trim().toLowerCase();
	if (!q) return commands;
	const scored: { command: Command; score: number }[] = [];
	for (const command of commands) {
		const label = command.label.toLowerCase();
		const extra = (command.keywords ?? '').toLowerCase();
		let score = -1;
		if (label.startsWith(q)) score = 3;
		else if (label.split(/\s+/).some((w) => w.startsWith(q))) score = 2;
		else if (label.includes(q)) score = 1;
		else if (extra.includes(q)) score = 0;
		if (score >= 0) scored.push({ command, score });
	}
	return scored.sort((a, b) => b.score - a.score).map((s) => s.command);
}
