function showAddEventModal() {
    document.getElementById("event-modal").style.display = "block";
}

function hideAddEventModal() {
    document.getElementById("event-modal").style.display = "none";
}

async function loadDropdowns() {
    const cryptoRes = await fetch("/api/cryptos");
    const cryptoData = await cryptoRes.json();
    const cryptoBox = document.getElementById("crypto-checkboxes");

    cryptoData.forEach(c => {
        const label = document.createElement("label");
        const input = document.createElement("input");
        input.type = "checkbox";
        input.value = c.name;
        input.name = "cryptos";
        label.appendChild(input);
        label.appendChild(document.createTextNode(" " + c.name));
        cryptoBox.appendChild(label);
    });

    const eventRes = await fetch("/api/events");
    const events = await eventRes.json();
    const eventSelect = document.getElementById("event-select");

    const grouped = {};
    events.forEach(e => {
        if (!grouped[e.category]) grouped[e.category] = [];
        grouped[e.category].push(e);
    });

    for (const [category, evts] of Object.entries(grouped)) {
        const optGroup = document.createElement("optgroup");
        optGroup.label = category.toUpperCase();
        evts.forEach(e => {
            const opt = document.createElement("option");
            opt.value = e.id;
            opt.textContent = `${e.date} : ${e.title}`;
            optGroup.appendChild(opt);
        });
        eventSelect.appendChild(optGroup);
    }

    $('.js-example-basic-multiple').select2({
        placeholder: "Wybierz wydarzenia",
        theme: "classic",
        width: ''
    });
}

async function generateCharts() {
    const selectedCryptos = Array.from(document.querySelectorAll("input[name='cryptos']:checked")).map(el => el.value);
    const selectedEvents = Array.from(document.getElementById("event-select").selectedOptions).map(el => el.value);

    if (selectedCryptos.length === 0 || selectedEvents.length === 0) {
        alert("Wybierz przynajmniej jedną kryptowalutę i jedno wydarzenie.");
        return;
    }

    const res = await fetch("/api/analysis", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ cryptos: selectedCryptos, events: selectedEvents })
    });

    const result = await res.json();
    const rawLabels = result.labels;
    const datasets = result.datasets;
    const labels = Array.from({ length: rawLabels.length }, (_, i) => i - Math.floor(rawLabels.length / 2));

    const groupedByEvent = {};
    const errors = [];

    datasets.forEach(ds => {
        const [crypto, eventTitle, eventDate] = ds.label.split(" – ");
        const key = `${eventDate} – ${eventTitle}`;

        if (!ds.data || ds.data.length !== labels.length) {
            errors.push(crypto);
            return;
        }

        const base = ds.data[Math.floor(ds.data.length / 2)];
        if (!base || base == 0) {
            errors.push(crypto);
            return;
        }

        const percentData = ds.data.map(v => ((v - base) / base * 100).toFixed(2));

        if (!groupedByEvent[key]) groupedByEvent[key] = [];
        groupedByEvent[key].push({
            ...ds,
            label: crypto,
            data: percentData
        });
    });

    if (errors.length > 0) {
        alert("Brak danych w okresie wybranego wydarzenia dla kryptowalut:\n" + errors.join(", "));
        return;
    }

    const chartsDiv = document.getElementById("charts");
    chartsDiv.innerHTML = "";

    Object.entries(groupedByEvent).forEach(([eventTitle, dsGroup], index) => {
        const canvas = document.createElement("canvas");
        canvas.id = "chart" + index;
        chartsDiv.appendChild(canvas);

        new Chart(canvas.getContext("2d"), {
            type: "line",
            data: {
                labels: labels,
                datasets: dsGroup
            },
            options: {
                responsive: true,
                plugins: {
                    title: {
                        display: true,
                        text: eventTitle,
                        font: { size: 18 },
                        color: '#000'
                    },
                    legend: {
                        position: "top",
                        labels: { color: '#000' }
                    },
                    annotation: {
                        annotations: {
                            lineZeroY: {
                                type: 'line',
                                xMin: 0,
                                xMax: 0,
                                borderColor: 'red',
                                borderWidth: 2
                            },
                            lineZeroX: {
                                type: 'line',
                                yMin: 0,
                                yMax: 0,
                                borderColor: 'grey',
                                borderWidth: 1
                            }
                        }
                    }
                },
                scales: {
                    x: {
                        type: 'linear',
                        title: { display: true, text: "Dni od wydarzenia" },
                        ticks: { stepSize: 5, color: '#000' }
                    },
                    y: {
                        title: { display: true, text: "Zmiana ceny (%)" },
                        ticks: { color: '#000' }
                    }
                },
                elements: {
                    point: { radius: 3 }
                }
            },
            plugins: [Chart.registry.getPlugin('annotation')]
        });
    });
}

document.addEventListener("DOMContentLoaded", function () {
    loadDropdowns();  // tylko raz!

    const form = document.getElementById("event-form");
    if (!form) return;

    form.addEventListener("submit", async function (e) {
        e.preventDefault();

        const title = form.title.value.trim();
        const category = form.category.value.trim();
        const date = form.date.value;

        if (!title || !category || !date) {
            alert("Uzupełnij wszystkie pola.");
            return;
        }

        try {
            const res = await fetch("/api/add-event", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ title, category, date })
            });

            const data = await res.json();

            if (res.ok) {
                hideAddEventModal();

                const eventSelect = document.getElementById("event-select");
                let group = Array.from(eventSelect.querySelectorAll("optgroup")).find(
                    g => g.label === category.toUpperCase()
                );

                if (!group) {
                    group = document.createElement("optgroup");
                    group.label = category.toUpperCase();
                    eventSelect.appendChild(group);
                }

                const opt = document.createElement("option");
                opt.value = data.id;
                opt.textContent = `${date} : ${title}`;
                opt.selected = true;
                group.appendChild(opt);

                const currentValues = $(eventSelect).val() || [];
                $(eventSelect).val([...currentValues, data.id.toString()]).trigger("change");
            } else {
                alert("Błąd: " + (data.error || "Nieznany błąd"));
            }
        } catch (err) {
            console.error("Błąd sieci:", err);
            alert("Wystąpił błąd podczas zapisu.");
        }
    });
});
