export class StatisticalAnalytics {
    static summarize(records) {
        if (!Array.isArray(records)) {
            throw new TypeError("Records must be an array");
        }

        if (records.length > 1000) {
            throw new RangeError("Too many records");
        }

        let samples = 0;
        let delivered = 0;
        let lost = 0;

        const ratios = [];

        for (const record of records) {
            if (
                record === null ||
                typeof record !== "object" ||
                record.dataType !== "synthetic"
            ) {
                throw new TypeError("Synthetic record required");
            }

            const {
                samples: n,
                delivered: d,
                lost: l
            } = record;

            if (
                !Number.isInteger(n) ||
                !Number.isInteger(d) ||
                !Number.isInteger(l)
            ) {
                throw new TypeError("Invalid sample counts");
            }

            if (
                n < 1 ||
                n > 100000 ||
                d < 0 ||
                l < 0 ||
                d + l !== n
            ) {
                throw new RangeError("Invalid sample conservation");
            }

            samples += n;
            delivered += d;
            lost += l;

            ratios.push(d / n);
        }

        const count = ratios.length;

        const mean = count
            ? ratios.reduce((a, b) => a + b, 0) / count
            : null;

        const sorted = [...ratios].sort((a, b) => a - b);

        const median = count === 0
            ? null
            : count % 2 === 1
                ? sorted[Math.floor(count / 2)]
                : (
                    sorted[count / 2 - 1] +
                    sorted[count / 2]
                ) / 2;

        const variance = count
            ? ratios.reduce(
                (sum, value) => sum + (value - mean) ** 2,
                0
            ) / count
            : null;

        return Object.freeze({
            mode: "offline-descriptive-statistics",
            dataType: "synthetic",
            count,
            samples,
            delivered,
            lost,
            mean,
            median,
            minimum: count ? sorted[0] : null,
            maximum: count ? sorted[count - 1] : null,
            standardDeviation: count
                ? Math.sqrt(variance)
                : null,
            weightedDeliveryRatio: samples
                ? delivered / samples
                : null
        });
    }
}
