const LOSS_RATIOS = Object.freeze([
    0.00,
    0.05,
    0.20,
    0.50,
    0.80,
    1.00
]);

const PROFILE_NAMES = Object.freeze([
    "STANDBY",
    "LOW",
    "MODERATE",
    "HIGH",
    "CRITICAL",
    "MAXIMUM"
]);

export class SimulationController {

    #state = "STANDBY";
    #selectedLevel = 0;
    #activeLevel = 0;

    selectLevel(level) {
        if (!Number.isInteger(level)) {
            throw new TypeError("Level must be an integer");
        }

        if (level < 0 || level > 5) {
            throw new RangeError("Invalid simulation level");
        }

        if (this.#state !== "STANDBY") {
            throw new Error("Selection requires standby");
        }

        this.#selectedLevel = level;

        return this.snapshot();
    }

    start() {
        if (this.#state !== "STANDBY") {
            throw new Error("Invalid start transition");
        }

        if (this.#selectedLevel === 0) {
            throw new Error("Select a nonzero model level");
        }

        this.#activeLevel = this.#selectedLevel;
        this.#state = "RUNNING";

        return this.snapshot();
    }

    stop() {
        if (this.#state !== "RUNNING") {
            throw new Error("Invalid stop transition");
        }

        this.#state = "STANDBY";
        this.#selectedLevel = 0;
        this.#activeLevel = 0;

        return this.snapshot();
    }

    emergencyStop() {
        this.#state = "EMERGENCY";
        this.#selectedLevel = 0;
        this.#activeLevel = 0;

        return this.snapshot();
    }

    resetEmergency() {
        if (this.#state !== "EMERGENCY") {
            throw new Error("Emergency state required");
        }

        this.#state = "STANDBY";
        this.#selectedLevel = 0;
        this.#activeLevel = 0;

        return this.snapshot();
    }

    snapshot(samples = 1000) {
        if (!Number.isInteger(samples)) {
            throw new TypeError("Invalid sample type");
        }

        if (samples < 1 || samples > 100000) {
            throw new RangeError("Invalid sample count");
        }

        const level = this.#activeLevel;
        const ratio = LOSS_RATIOS[level];

        const lost = Math.round(samples * ratio);
        const delivered = samples - lost;

        return Object.freeze({
            mode: "offline-synthetic-model",
            dataType: "synthetic",
            state: this.#state,
            selectedLevel: this.#selectedLevel,
            activeLevel: level,
            profile: PROFILE_NAMES[level],
            samples,
            expectedLost: lost,
            expectedDelivered: delivered,
            expectedLossRatio: lost / samples,
            expectedDeliveryRatio: delivered / samples
        });
    }
}
