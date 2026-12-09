import test from "node:test";
import assert from "node:assert/strict";

import { StatisticalAnalytics } from "../../frontend/analytics.mjs";
import { ExperimentHistory } from "../../frontend/history.mjs";

const record = (samples, delivered) => ({
    dataType: "synthetic",
    samples,
    delivered,
    lost: samples - delivered
});

const summarize = records =>
    StatisticalAnalytics.summarize(records);

const dataset = [
    record(100, 80),
    record(200, 120)
];

const near = (actual, expected) => {
    assert.ok(Math.abs(actual - expected) < 1e-12);
};

test("01 - Empty history count", () => {
    assert.equal(summarize([]).count, 0);
});

test("02 - Empty history totals", () => {
    const r = summarize([]);
    assert.equal(r.samples, 0);
    assert.equal(r.delivered, 0);
    assert.equal(r.lost, 0);
});

test("03 - Empty history statistics", () => {
    const r = summarize([]);

    for (const key of [
        "mean",
        "median",
        "minimum",
        "maximum",
        "standardDeviation",
        "weightedDeliveryRatio"
    ]) {
        assert.equal(r[key], null);
    }
});

test("04 - Record count", () => {
    assert.equal(summarize(dataset).count, 2);
});

test("05 - Total samples", () => {
    assert.equal(summarize(dataset).samples, 300);
});

test("06 - Total delivered", () => {
    assert.equal(summarize(dataset).delivered, 200);
});

test("07 - Total lost", () => {
    assert.equal(summarize(dataset).lost, 100);
});

test("08 - Statistical conservation", () => {
    const r = summarize(dataset);
    assert.equal(r.delivered + r.lost, r.samples);
});

test("09 - Arithmetic mean", () => {
    near(summarize(dataset).mean, 0.7);
});

test("10 - Weighted mean", () => {
    near(summarize(dataset).weightedDeliveryRatio, 2 / 3);
});

test("11 - Minimum", () => {
    near(summarize(dataset).minimum, 0.6);
});

test("12 - Maximum", () => {
    near(summarize(dataset).maximum, 0.8);
});

test("13 - Even median", () => {
    near(summarize(dataset).median, 0.7);
});

test("14 - Odd median", () => {
    near(summarize([
        record(100, 20),
        record(100, 80),
        record(100, 50)
    ]).median, 0.5);
});

test("15 - Population standard deviation", () => {
    near(summarize(dataset).standardDeviation, 0.1);
});

test("16 - Single record deviation", () => {
    near(summarize([record(100, 75)]).standardDeviation, 0);
});

test("17 - Identical records deviation", () => {
    near(summarize([
        record(100, 50),
        record(100, 50)
    ]).standardDeviation, 0);
});

test("18 - Immutable result", () => {
    assert.ok(Object.isFrozen(summarize(dataset)));
});

test("19 - Synthetic data marker", () => {
    assert.equal(summarize(dataset).dataType, "synthetic");
});

test("20 - Offline mode marker", () => {
    assert.equal(
        summarize(dataset).mode,
        "offline-descriptive-statistics"
    );
});

test("21 - Reject invalid collection", () => {
    for (const value of [null, {}, "invalid", 42]) {
        assert.throws(() => summarize(value), TypeError);
    }
});

test("22 - Reject excessive records", () => {
    assert.throws(
        () => summarize(Array(1001).fill(record(1, 1))),
        RangeError
    );
});

test("23 - Reject external marker", () => {
    assert.throws(() => summarize([{
        ...record(100, 50),
        dataType: "external"
    }]), TypeError);
});

test("24 - Reject null record", () => {
    assert.throws(() => summarize([null]), TypeError);
});

test("25 - Reject nonfinite counts", () => {
    for (const value of [NaN, Infinity, -Infinity]) {
        assert.throws(() => summarize([{
            ...record(100, 50),
            samples: value
        }]), TypeError);
    }
});

test("26 - Reject fractional counts", () => {
    assert.throws(
        () => summarize([record(100, 50.5)]),
        TypeError
    );
});

test("27 - Reject invalid sample range", () => {
    for (const n of [0, -1, 100001]) {
        assert.throws(
            () => summarize([record(n, 0)]),
            RangeError
        );
    }
});

test("28 - Reject invalid conservation", () => {
    assert.throws(() => summarize([{
        ...record(100, 50),
        lost: 20
    }]), RangeError);
});

test("29 - Deterministic results", () => {
    assert.deepEqual(
        summarize(dataset),
        summarize(dataset)
    );
});

test("30 - Experiment history integration", () => {
    const history = new ExperimentHistory();

    for (const item of dataset) {
        history.add(item);
    }

    const result = summarize(history.list());

    assert.equal(result.count, 2);
    assert.equal(result.samples, 300);
    near(result.mean, 0.7);
    near(result.weightedDeliveryRatio, 2 / 3);
});
