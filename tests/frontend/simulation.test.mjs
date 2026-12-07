import test from "node:test";
import assert from "node:assert/strict";

import {
    SimulationController
} from "../../frontend/simulation.mjs";

const create = () => new SimulationController();

test("01 - Initial standby state", () => {
    assert.equal(create().snapshot().state, "STANDBY");
});

test("02 - Initial selected level", () => {
    assert.equal(create().snapshot().selectedLevel, 0);
});

test("03 - Initial active level", () => {
    assert.equal(create().snapshot().activeLevel, 0);
});

test("04 - Synthetic data marker", () => {
    assert.equal(create().snapshot().dataType, "synthetic");
});

test("05 - Offline mode marker", () => {
    assert.equal(
        create().snapshot().mode,
        "offline-synthetic-model"
    );
});

test("06 - Default sample count", () => {
    assert.equal(create().snapshot().samples, 1000);
});

test("07 - Baseline conservation", () => {
    const result = create().snapshot();

    assert.equal(result.expectedDelivered, 1000);
    assert.equal(result.expectedLost, 0);
});

test("08 - Selection does not activate model", () => {
    const controller = create();

    const result = controller.selectLevel(3);

    assert.equal(result.selectedLevel, 3);
    assert.equal(result.activeLevel, 0);
    assert.equal(result.state, "STANDBY");
});

test("09 - Start transition", () => {
    const controller = create();

    controller.selectLevel(2);

    const result = controller.start();

    assert.equal(result.state, "RUNNING");
    assert.equal(result.activeLevel, 2);
});

test("10 - Zero level start rejected", () => {
    assert.throws(() => create().start());
});

test("11 - Repeated start rejected", () => {
    const controller = create();

    controller.selectLevel(1);
    controller.start();

    assert.throws(() => controller.start());
});

test("12 - Selection while running rejected", () => {
    const controller = create();

    controller.selectLevel(1);
    controller.start();

    assert.throws(() => controller.selectLevel(2));
});

test("13 - Stop returns standby", () => {
    const controller = create();

    controller.selectLevel(2);
    controller.start();

    const result = controller.stop();

    assert.equal(result.state, "STANDBY");
    assert.equal(result.selectedLevel, 0);
    assert.equal(result.activeLevel, 0);
});

test("14 - Invalid stop rejected", () => {
    assert.throws(() => create().stop());
});

test("15 - Emergency from standby", () => {
    const result = create().emergencyStop();

    assert.equal(result.state, "EMERGENCY");
});

test("16 - Emergency clears model state", () => {
    const controller = create();

    controller.selectLevel(3);
    controller.start();

    const result = controller.emergencyStop();

    assert.equal(result.state, "EMERGENCY");
    assert.equal(result.selectedLevel, 0);
    assert.equal(result.activeLevel, 0);
});

test("17 - Emergency blocks start", () => {
    const controller = create();

    controller.emergencyStop();

    assert.throws(() => controller.start());
});

test("18 - Emergency blocks selection", () => {
    const controller = create();

    controller.emergencyStop();

    assert.throws(() => controller.selectLevel(1));
});

test("19 - Emergency reset", () => {
    const controller = create();

    controller.emergencyStop();

    const result = controller.resetEmergency();

    assert.equal(result.state, "STANDBY");
    assert.equal(result.activeLevel, 0);
    assert.equal(result.selectedLevel, 0);
});

test("20 - Invalid reset rejected", () => {
    assert.throws(() => create().resetEmergency());
});

test("21 - Invalid level types", () => {
    for (const value of [
        true, false, "2", null, undefined,
        NaN, Infinity, 1.5, [], {}
    ]) {
        assert.throws(
            () => create().selectLevel(value),
            TypeError
        );
    }
});

test("22 - Invalid level range", () => {
    for (const value of [-1, 6, 100]) {
        assert.throws(
            () => create().selectLevel(value),
            RangeError
        );
    }
});

test("23 - Invalid sample types", () => {
    for (const value of [
        true, "1000", null, NaN, Infinity, 1.5
    ]) {
        assert.throws(
            () => create().snapshot(value),
            TypeError
        );
    }
});

test("24 - Invalid sample range", () => {
    for (const value of [-1, 0, 100001]) {
        assert.throws(
            () => create().snapshot(value),
            RangeError
        );
    }
});

test("25 - Minimum sample count", () => {
    assert.equal(create().snapshot(1).samples, 1);
});

test("26 - Maximum sample count", () => {
    assert.equal(
        create().snapshot(100000).samples,
        100000
    );
});

test("27 - Statistical conservation", () => {
    for (let level = 0; level <= 5; level++) {
        const controller = create();

        if (level !== 0) {
            controller.selectLevel(level);
            controller.start();
        }

        for (const samples of [1, 7, 1000, 100000]) {
            const result = controller.snapshot(samples);

            assert.equal(
                result.expectedDelivered +
                result.expectedLost,
                samples
            );

            assert.ok(result.expectedLost >= 0);
            assert.ok(result.expectedDelivered >= 0);
        }
    }
});

test("28 - Deterministic snapshots", () => {
    const controller = create();

    controller.selectLevel(2);
    controller.start();

    assert.deepEqual(
        controller.snapshot(),
        controller.snapshot()
    );
});

test("29 - Immutable snapshot", () => {
    const result = create().snapshot();

    assert.ok(Object.isFrozen(result));

    assert.throws(() => {
        result.activeLevel = 4;
    }, TypeError);
});

test("30 - Independent controller instances", () => {
    const first = create();
    const second = create();

    first.selectLevel(3);
    first.start();

    assert.equal(first.snapshot().state, "RUNNING");
    assert.equal(second.snapshot().state, "STANDBY");
    assert.equal(second.snapshot().activeLevel, 0);
});
