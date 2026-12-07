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
            "timing"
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
