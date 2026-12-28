// The demo has no containers to open a console on: a terminal that shows one line.
export class Terminal { constructor() {} loadAddon() {} open(el) { el.textContent = "The demo has no containers: the console opens on a real installation."; } write() {} writeln() {} onData() { return { dispose() {} }; } dispose() {} focus() {} }
export class FitAddon { fit() {} dispose() {} }
