import test from "node:test";
import assert from "node:assert/strict";
import { ExperimentHistory } from "../../frontend/history.mjs";

const sample = Object.freeze({
    dataType: "synthetic",
    samples: 100,
    delivered: 95,
    lost: 5
});

test("01 - Initial count", () => {
    assert.equal(new ExperimentHistory().count(), 0);
});

test("02 - Initial list", () => {
    assert.deepEqual(new ExperimentHistory().list(), []);
});

test("03 - Add record", () => {
    const h = new ExperimentHistory();
    h.add(sample);
    assert.equal(h.count(), 1);
});

test("04 - First identifier", () => {
    assert.equal(new ExperimentHistory().add(sample).id, 1);
});

test("05 - Sequential identifiers", () => {
    const h = new ExperimentHistory();
    h.add(sample);
    assert.equal(h.add(sample).id, 2);
});

test("06 - Synthetic marker", () => {
    assert.equal(
        new ExperimentHistory().add(sample).dataType,
        "synthetic"
    );
});

test("07 - Delivery ratio", () => {
    assert.equal(
        new ExperimentHistory().add(sample).deliveryRatio,
        0.95
    );
});

test("08 - Record conservation", () => {
    const r = new ExperimentHistory().add(sample);
    assert.equal(r.delivered + r.lost, r.samples);
});

test("09 - Immutable record", () => {
    assert.ok(Object.isFrozen(
        new ExperimentHistory().add(sample)
    ));
});

test("10 - Immutable list", () => {
    assert.ok(Object.isFrozen(
        new ExperimentHistory().list()
    ));
});

test("11 - Invalid capacity type", () => {
    assert.throws(() => new ExperimentHistory("10"), TypeError);
});

test("12 - Invalid minimum capacity", () => {
    assert.throws(() => new ExperimentHistory(0), RangeError);
});

test("13 - Invalid maximum capacity", () => {
    assert.throws(() => new ExperimentHistory(1001), RangeError);
});

test("14 - Minimum capacity", () => {
    const h = new ExperimentHistory(1);
    h.add(sample);
    h.add(sample);
    assert.equal(h.count(), 1);
});

test("15 - Maximum capacity", () => {
    const h = new ExperimentHistory(1000);
    assert.equal(h.count(), 0);
});

test("16 - Oldest record eviction", () => {
    const h = new ExperimentHistory(2);
    h.add(sample);
    h.add(sample);
    h.add(sample);
    assert.deepEqual(h.list().map(r => r.id), [2, 3]);
});

test("17 - Reject null", () => {
    assert.throws(
        () => new ExperimentHistory().add(null),
        TypeError
    );
});

test("18 - Reject arrays", () => {
    assert.throws(
        () => new ExperimentHistory().add([]),
        TypeError
    );
});

test("19 - Reject external data", () => {
    assert.throws(() => new ExperimentHistory().add({
        ...sample,
        dataType: "external"
    }), TypeError);
});

test("20 - Reject fractional counts", () => {
    assert.throws(() => new ExperimentHistory().add({
        ...sample,
        delivered: 95.5
    }), TypeError);
});

test("21 - Reject negative counts", () => {
    assert.throws(() => new ExperimentHistory().add({
        ...sample,
        delivered: -1,
        lost: 101
    }), RangeError);
});

test("22 - Reject inconsistent counts", () => {
    assert.throws(() => new ExperimentHistory().add({
        ...sample,
        lost: 10
    }), RangeError);
});

test("23 - Clear history", () => {
    const h = new ExperimentHistory();
    h.add(sample);
    h.clear();
    assert.equal(h.count(), 0);
});

test("24 - Identifier preserved after clear", () => {
    const h = new ExperimentHistory();
    h.add(sample);
    h.clear();
    assert.equal(h.add(sample).id, 2);
});

test("25 - Independent history instances", () => {
    const first = new ExperimentHistory();
    const second = new ExperimentHistory();

    first.add(sample);

    assert.equal(first.count(), 1);
    assert.equal(second.count(), 0);
});
