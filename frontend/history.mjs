export class ExperimentHistory {
    #records = [];
    #nextId = 1;
    #capacity;

    constructor(capacity = 100) {
        if (!Number.isInteger(capacity)) {
            throw new TypeError("Capacity must be an integer");
        }

        if (capacity < 1 || capacity > 1000) {
            throw new RangeError("Invalid history capacity");
        }

        this.#capacity = capacity;
    }

    add(record) {
        if (
            record === null ||
            typeof record !== "object" ||
            Array.isArray(record)
        ) {
            throw new TypeError("Invalid record");
        }

        if (record.dataType !== "synthetic") {
            throw new TypeError("Synthetic data required");
        }

        const { samples, delivered, lost } = record;

        if (
            !Number.isInteger(samples) ||
            !Number.isInteger(delivered) ||
            !Number.isInteger(lost)
        ) {
            throw new TypeError("Invalid sample counts");
        }

        if (
            samples < 1 ||
            samples > 100000 ||
            delivered < 0 ||
            lost < 0 ||
            delivered + lost !== samples
        ) {
            throw new RangeError("Invalid sample conservation");
        }

        const entry = Object.freeze({
            id: this.#nextId++,
            dataType: "synthetic",
            samples,
            delivered,
            lost,
            deliveryRatio: delivered / samples
        });

        this.#records.push(entry);

        if (this.#records.length > this.#capacity) {
            this.#records.shift();
        }

        return entry;
    }

    list() {
        return Object.freeze([...this.#records]);
    }

    count() {
        return this.#records.length;
    }

    clear() {
        this.#records = [];
    }
}
