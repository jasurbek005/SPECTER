import { SimulationController } from "./simulation.mjs";


import { ExperimentHistory } from "./history.mjs";
import { StatisticalAnalytics } from "./analytics.mjs";
import { ExperimentExporter } from "./export.mjs";

"use strict";

const element = (id) => document.getElementById(id);

function setText(id, value) {
    element(id).textContent = String(value);
}

function percentage(value) {
    return `${(value * 100).toFixed(1)}%`;
}

function createItem(title, description) {
    const item = document.createElement("article");
    item.className = "item";

    const heading = document.createElement("h3");
    heading.textContent = title;

    const text = document.createElement("p");
    text.textContent = description;

    item.append(heading, text);

    return item;
}

function renderRegistry(id, entries, idKey) {
    const container = element(id);

    container.replaceChildren();

    for (const entry of entries) {
        container.append(
            createItem(
                `${entry[idKey]} — ${entry.name}`,
                entry.description
            )
        );
    }
}

function renderMetrics(id, metrics) {
    const container = element(id);

    container.replaceChildren();

    for (const [name, value] of metrics) {
        container.append(
            createItem(name, value)
        );
    }
}

function renderDashboard(data) {
    if (
        data.application !== "SPECTER" ||
        data.mode !== "offline-simulation" ||
        data.data_type !== "synthetic"
    ) {
        throw new Error("Invalid dashboard data");
    }

    setText("protocol-count", data.protocols.length);
    setText("scenario-count", data.scenarios.length);
    setText("sample-count", data.simulation.samples);

    setText(
        "delivery",
        percentage(
            data.simulation.expected_delivery_ratio
        )
    );

    setText(
        "loss",
        percentage(
            data.simulation.expected_loss_ratio
        )
    );

    renderRegistry(
        "protocols",
        data.protocols,
        "protocol_id"
    );

    renderRegistry(
        "scenarios",
        data.scenarios,
        "scenario_id"
    );

    renderDefenseAnalytics(data.defense_analytics);

    const defense = data.defense_example.evaluation;

    renderMetrics("defense", [
        ["Accuracy", percentage(defense.accuracy)],
        ["Precision", percentage(defense.precision)],
        ["Recall", percentage(defense.recall)],
        ["F1 Score", percentage(defense.f1_score)]
    ]);

    const timing = data.timing_example;

    renderMetrics("timing", [
        [
            "Detection Latency",
            `${timing.detection_latency} s`
        ],
        [
            "Recovery Duration",
            `${timing.recovery_duration} s`
        ],
        [
            "Total Elapsed",
            `${timing.total_elapsed} s`
        ]
    ]);
}

async function refreshDashboard() {
    const button = element("refresh");

    if (button.disabled) {
        return;
    }

    button.disabled = true;

    setText("connection", "CONNECTING");
    setText("message", "Loading synthetic snapshot...");

    const controller = new AbortController();

    const timeout = setTimeout(
        () => controller.abort(),
        5000
    );

    try {
        const response = await fetch(
            "/api/dashboard",
            {
                method: "GET",
                cache: "no-store",
                credentials: "same-origin",
                signal: controller.signal
            }
        );

        if (!response.ok) {
            throw new Error(
                `HTTP ${response.status}`
            );
        }

        const data = await response.json();

        renderDashboard(data);

        setText("connection", "CONNECTED");

        setText(
            "message",
            "Synthetic snapshot loaded successfully"
        );

    } catch (error) {
        setText("connection", "DISCONNECTED");

        for (const id of [
            "protocol-count",
            "scenario-count",
            "sample-count",
            "delivery",
            "loss"
        ]) {
            setText(id, "--");
        }

        for (const id of [
            "protocols",
            "scenarios",
            "defense",
            "timing",
            "defense-classification",
            "defense-confusion",
            "defense-error-rates"
        ]) {
            element(id).replaceChildren();
        }

        setText(
            "message",
            "Local backend unavailable or invalid response"
        );

        console.error(error);

    } finally {
        clearTimeout(timeout);
        button.disabled = false;
    }
}

document.addEventListener(
    "DOMContentLoaded",
    () => {
        element("refresh").addEventListener(
            "click",
            refreshDashboard
        );

        refreshDashboard();
    }
);

// Browser-local synthetic model controls.

function initializeSimulationPanel() {
    const controller = new SimulationController();

    const level = document.getElementById("model-level");
    const start = document.getElementById("model-start");
    const stop = document.getElementById("model-stop");
    const emergency = document.getElementById("model-emergency");
    const reset = document.getElementById("model-reset");
    const message = document.getElementById("model-message");

    function render() {
        const result = controller.snapshot();

        document.getElementById("model-state").textContent =
            result.state;

        document.getElementById("model-samples").textContent =
            String(result.samples);

        document.getElementById("model-delivered").textContent =
            String(result.expectedDelivered);

        document.getElementById("model-lost").textContent =
            String(result.expectedLost);

        document.getElementById("model-progress").value =
            result.expectedDeliveryRatio * 100;

        level.value = String(result.selectedLevel);

        const standby = result.state === "STANDBY";
        const running = result.state === "RUNNING";
        const blocked = result.state === "EMERGENCY";

        level.disabled = !standby;

        start.disabled =
            !standby || result.selectedLevel === 0;

        stop.disabled = !running;
        emergency.disabled = blocked;
        reset.disabled = !blocked;
    }

    function transition(action, successMessage) {
        try {
            action();
            message.textContent = successMessage;
        } catch (error) {
            message.textContent = "Invalid model transition";
            console.error(error);
        } finally {
            render();
        }
    }

    level.addEventListener("change", () => {
        transition(
            () => controller.selectLevel(Number(level.value)),
            "Synthetic model level selected"
        );
    });

    start.addEventListener("click", () => {
        transition(
            () => controller.start(),
            "Synthetic calculation active"
        );
    });

    stop.addEventListener("click", () => {
        transition(
            () => controller.stop(),
            "Synthetic model stopped"
        );
    });

    emergency.addEventListener("click", () => {
        transition(
            () => controller.emergencyStop(),
            "Synthetic model blocked"
        );
    });

    reset.addEventListener("click", () => {
        transition(
            () => controller.resetEmergency(),
            "Synthetic model reset"
        );
    });

    render();
}

document.addEventListener(
    "DOMContentLoaded",
    initializeSimulationPanel
);


// Independent synthetic analytics demonstration.

function initializeAnalyticsPanel() {
    const history = new ExperimentHistory(100);

    const demo = element("analytics-demo");
    const clear = element("analytics-clear");
    const jsonButton = element("analytics-json");
    const csvButton = element("analytics-csv");

    function exportExample(format) {
        const records = history.list();

        if (records.length === 0) {
            return;
        }

        let url;

        try {
            const isJSON = format === "json";

            const content = isJSON
                ? ExperimentExporter.toJSON(records)
                : ExperimentExporter.toCSV(records);

            const blob = new Blob([content], {
                type: isJSON
                    ? "application/json;charset=utf-8"
                    : "text/csv;charset=utf-8"
            });

            url = URL.createObjectURL(blob);

            const link = document.createElement("a");

            link.href = url;
            link.download = isJSON
                ? "specter-experiments.json"
                : "specter-experiments.csv";

            document.body.append(link);

            try {
                link.click();
            } finally {
                link.remove();
            }

            setText(
                "analytics-message",
                "Synthetic export requested"
            );

        } catch (error) {
            setText(
                "analytics-message",
                "Export failed"
            );
            console.error(error);

        } finally {
            if (url) {
                setTimeout(
                    () => URL.revokeObjectURL(url),
                    1000
                );
            }
        }
    }

    jsonButton.addEventListener(
        "click",
        () => exportExample("json")
    );

    csvButton.addEventListener(
        "click",
        () => exportExample("csv")
    );

    const format = value =>
        value === null ? "--" : percentage(value);

    function renderAnalytics() {
        const records = history.list();
        const stats = StatisticalAnalytics.summarize(records);

        setText("analytics-count", stats.count);
        setText("analytics-samples", stats.samples);
        setText("analytics-mean", format(stats.mean));
        setText(
            "analytics-weighted",
            format(stats.weightedDeliveryRatio)
        );
        setText("analytics-median", format(stats.median));

        setText(
            "analytics-deviation",
            stats.standardDeviation === null
                ? "--"
                : `${(stats.standardDeviation * 100).toFixed(2)} pp`
        );

        const chart = element("analytics-chart");
        const rows = element("analytics-rows");

        chart.replaceChildren();
        rows.replaceChildren();

        for (const record of records) {
            const bar = document.createElement("div");
            bar.className = "analytics-bar";

            const label = document.createElement("span");
            label.textContent = `E${record.id}`;

            const progress = document.createElement("progress");
            progress.max = 100;
            progress.value = record.deliveryRatio * 100;
            progress.setAttribute(
                "aria-label",
                `Example ${record.id} delivery ratio`
            );

            const value = document.createElement("span");
            value.textContent = percentage(record.deliveryRatio);

            bar.append(label, progress, value);
            chart.append(bar);

            const row = document.createElement("tr");

            for (const field of [
                record.id,
                record.samples,
                record.delivered,
                record.lost,
                percentage(record.deliveryRatio)
            ]) {
                const cell = document.createElement("td");
                cell.textContent = String(field);
                row.append(cell);
            }

            rows.append(row);
        }

        clear.disabled = records.length === 0;
        jsonButton.disabled = records.length === 0;
        csvButton.disabled = records.length === 0;
    }

    demo.addEventListener("click", () => {
        history.clear();

        for (const delivered of [800, 900, 750, 850, 900]) {
            history.add({
                dataType: "synthetic",
                samples: 1000,
                delivered,
                lost: 1000 - delivered
            });
        }

        renderAnalytics();
        setText(
            "analytics-message",
            "Fixed synthetic example dataset loaded"
        );
    });

    clear.addEventListener("click", () => {
        history.clear();
        renderAnalytics();
        setText("analytics-message", "Example history cleared");
    });

    renderAnalytics();
}

document.addEventListener(
    "DOMContentLoaded",
    initializeAnalyticsPanel
);


/* Fixed educational classification results. */

function renderDefenseAnalytics(data) {

    const selector = element("defense-dataset");

    selector.disabled = true;
    selector.onchange = null;
    selector.replaceChildren();

    for (const id of [
        "defense-classification",
        "defense-confusion",
        "defense-error-rates"
    ]) {
        element(id).replaceChildren();
    }

    if (
        !data ||
        data.data_type !== "synthetic" ||
        !Array.isArray(data.datasets) ||
        data.datasets.length !== 4
    ) {
        setText(
            "defense-analytics-status",
            "Synthetic data unavailable"
        );
        return;
    }

    const datasets = new Map();

    for (const dataset of data.datasets) {

        datasets.set(dataset.dataset_id, dataset);

        const option = document.createElement("option");

        option.value = dataset.dataset_id;

        option.textContent =
            `${dataset.dataset_id} - ${dataset.dataset_name}`;

        selector.append(option);
    }

    const format = value =>
        value === null ? "N/A" : percentage(value);

    function renderSelected() {

        const dataset = datasets.get(selector.value);

        if (!dataset) {
            return;
        }

        const metrics = dataset.evaluation;

        renderMetrics("defense-classification", [
            ["Accuracy", format(metrics.accuracy)],
            ["Precision", format(metrics.precision)],
            ["Recall", format(metrics.recall)],
            ["F1 Score", format(metrics.f1_score)]
        ]);

        renderMetrics("defense-confusion", [
            ["True Positive", String(metrics.true_positive)],
            ["False Negative", String(metrics.false_negative)],
            ["False Positive", String(metrics.false_positive)],
            ["True Negative", String(metrics.true_negative)]
        ]);

        renderMetrics("defense-error-rates", [
            ["False Positive Rate",
                format(dataset.false_positive_rate)],
            ["False Negative Rate",
                format(dataset.false_negative_rate)]
        ]);

        setText(
            "defense-analytics-status",
            `Synthetic observations: ${metrics.samples}`
        );
    }

    selector.onchange = renderSelected;
    selector.disabled = false;

    renderSelected();
}
