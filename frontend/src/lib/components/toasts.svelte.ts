export type ToastTone = 'info' | 'success' | 'error';

export type Toast = { id: number; message: string; tone: ToastTone };

class Toasts {
	items = $state<Toast[]>([]);
	#next = 1;

	push(message: string, tone: ToastTone = 'info', timeout = 4500): number {
		const id = this.#next++;
		this.items.push({ id, message, tone });
		if (timeout > 0) setTimeout(() => this.dismiss(id), timeout);
		return id;
	}

	dismiss(id: number): void {
		this.items = this.items.filter((t) => t.id !== id);
	}
}

export const toasts = new Toasts();
