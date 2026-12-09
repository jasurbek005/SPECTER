import test from "node:test";
import assert from "node:assert/strict";

import { ExperimentExporter } from "../../frontend/export.mjs";
import { ExperimentHistory } from "../../frontend/history.mjs";

const record = (id = 1, delivered = 80) => ({
    id,
    dataType: "synthetic",
    samples: 100,
    delivered,
    lost: 100 - delivered
});

const dataset = [
    record(1, 80),
    record(2, 60)
];

const json = records =>
    JSON.parse(ExperimentExporter.toJSON(records));

const csv = records =>
    ExperimentExporter.toCSV(records);

test("01 - Valid JSON", () => {
    assert.doesNotThrow(() => json(dataset));
});

test("02 - Schema version", () => {
    assert.equal(json(dataset).schemaVersion, "0.3.0");
});

test("03 - Application marker", () => {
    assert.equal(json(dataset).application, "SPECTER");
});

test("04 - Synthetic marker", () => {
    assert.equal(json(dataset).dataType, "synthetic");
});

test("05 - Offline mode", () => {
    assert.equal(
        json(dataset).mode,
        "offline-statistical-export"
    );
});

test("06 - Record count", () => {
    assert.equal(json(dataset).records.length, 2);
});

test("07 - Total samples", () => {
    assert.equal(json(dataset).summary.samples, 200);
});

test("08 - Total delivered", () => {
    assert.equal(json(dataset).summary.delivered, 140);
});

test("09 - Total lost", () => {
    assert.equal(json(dataset).summary.lost, 60);
});

test("10 - Statistical conservation", () => {
    const s = json(dataset).summary;
    assert.equal(s.delivered + s.lost, s.samples);
});

test("11 - Delivery ratio recalculation", () => {
    const input = {
        ...record(),
        deliveryRatio: 999
    };

    assert.equal(
        json([input]).records[0].deliveryRatio,
        0.8
    );
});

test("12 - Empty JSON export", () => {
    const result = json([]);
    assert.equal(result.records.length, 0);
    assert.equal(result.summary.count, 0);
    assert.equal(result.summary.mean, null);
});

test("13 - CSV header", () => {
    assert.equal(
        csv(dataset).split("\n")[0],
        "id,data_type,samples,delivered,lost,delivery_ratio"
    );
});

test("14 - CSV row count", () => {
    assert.equal(csv(dataset).trim().split("\n").length, 3);
});

test("15 - CSV row values", () => {
    assert.equal(
        csv(dataset).split("\n")[1],
        "1,synthetic,100,80,20,0.8"
    );
});

test("16 - Empty CSV export", () => {
    assert.equal(csv([]).trim().split("\n").length, 1);
});

test("17 - JSON deterministic output", () => {
    assert.equal(
        ExperimentExporter.toJSON(dataset),
        ExperimentExporter.toJSON(dataset)
    );
});

test("18 - CSV deterministic output", () => {
    assert.equal(csv(dataset), csv(dataset));
});

test("19 - Reject invalid collection", () => {
    assert.throws(() => json(null), TypeError);
});

test("20 - Reject external data", () => {
    assert.throws(() => json([{
        ...record(),
        dataType: "external"
    }]), TypeError);
});

test("21 - Reject duplicate identifiers", () => {
    assert.throws(
        () => json([record(1), record(1)]),
        RangeError
    );
});

test("22 - Reject zero identifier", () => {
    assert.throws(() => json([record(0)]), RangeError);
});

test("23 - Reject negative identifier", () => {
    assert.throws(() => json([record(-1)]), RangeError);
});

test("24 - Reject fractional identifier", () => {
    assert.throws(() => json([record(1.5)]), RangeError);
});

test("25 - Reject unsafe identifier", () => {
    assert.throws(
        () => json([record(Number.MAX_SAFE_INTEGER + 1)]),
        RangeError
    );
});

test("26 - Reject invalid conservation", () => {
    assert.throws(() => json([{
        ...record(),
        lost: 99
    }]), RangeError);
});

test("27 - Reject nonfinite sample count", () => {
    assert.throws(() => json([{
        ...record(),
        samples: Infinity
    }]), TypeError);
});

test("28 - CSV rejects invalid identifiers", () => {
    assert.throws(() => csv([record("=1+1")]), RangeError);
});

test("29 - Input remains unchanged", () => {
    const before = JSON.stringify(dataset);

    json(dataset);
    csv(dataset);

    assert.equal(JSON.stringify(dataset), before);
});

test("30 - Experiment history integration", () => {
    const history = new ExperimentHistory();

    history.add({
        dataType: "synthetic",
        samples: 100,
        delivered: 80,
        lost: 20
    });

    const result = json(history.list());

    assert.equal(result.records.length, 1);
    assert.equal(result.records[0].id, 1);
    assert.equal(result.summary.samples, 100);
});
