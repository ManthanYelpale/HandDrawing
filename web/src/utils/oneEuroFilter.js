/**
 * 1€ Filter Implementation (JS Port)
 * Tuned for consistency (beta=0.0) -> No adaptive speed, constant heavy smoothing.
 */
export class OneEuroFilter {
    constructor(t0, x0, dx0 = 0.0, minCutoff = 0.4, beta = 0.0, dCutoff = 1.0) {
        this.tPrev = t0;
        this.xPrev = x0;
        this.dxPrev = dx0;
        this.minCutoff = minCutoff;
        this.beta = beta;
        this.dCutoff = dCutoff;
    }

    smoothingFactor(t_e, cutoff) {
        const r = 2 * Math.PI * cutoff * t_e;
        return r / (r + 1);
    }

    exponentialSmoothing(a, x, xPrev) {
        return a * x + (1 - a) * xPrev;
    }

    filter(t, x) {
        const t_e = t - this.tPrev;
        // Avoid division by zero
        if (t_e <= 0) return this.xPrev;

        // The filtered derivative of the signal.
        const a_d = this.smoothingFactor(t_e, this.dCutoff);
        const dx = (x - this.xPrev) / t_e;
        const dxHat = this.exponentialSmoothing(a_d, dx, this.dxPrev);

        // The filtered signal.
        const cutoff = this.minCutoff + this.beta * Math.abs(dxHat);
        const a = this.smoothingFactor(t_e, cutoff);
        const xHat = this.exponentialSmoothing(a, x, this.xPrev);

        this.xPrev = xHat;
        this.dxPrev = dxHat;
        this.tPrev = t;
        return xHat;
    }
}
