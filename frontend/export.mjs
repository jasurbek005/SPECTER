import { StatisticalAnalytics } from "./analytics.mjs";

export class ExperimentExporter {
    static #normalize(records) {
        StatisticalAnalytics.summarize(records);

        const ids = new Set();

        return records.map(record => {
            const { id, samples, delivered, lost } = record;

            if (!Number.isSafeInteger(id) || id < 1) {
                throw new RangeError("Invalid record identifier");
            }

            if (ids.has(id)) {
                throw new RangeError("Duplicate identifier");
            }

            ids.add(id);

            return {
                id,
                dataType: "synthetic",
                samples,
                delivered,
                lost,
                deliveryRatio: delivered / samples
            };
        });
    }

    static toJSON(records) {
        const normalized = this.#normalize(records);

        return JSON.stringify({
            schemaVersion: "0.3.0",
            application: "SPECTER",
            mode: "offline-statistical-export",
            dataType: "synthetic",
            summary: StatisticalAnalytics.summarize(normalized),
            records: normalized
        }, null, 2);
    }

    static toCSV(records) {
        const normalized = this.#normalize(records);

        const header = [
            "id",
            "data_type",
            "samples",
            "delivered",
            "lost",
            "delivery_ratio"
        ].join(",");

        const rows = normalized.map(record => [
            record.id,
            record.dataType,
            record.samples,
            record.delivered,
            record.lost,
            record.deliveryRatio
        ].join(","));

        return [header, ...rows].join("\n") + "\n";
    }
}
