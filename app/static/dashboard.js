const token = localStorage.getItem("jwt");
if (!token) {
    alert("Musisz być zalogowany.");
    window.location.href = "/auth";
}

function logout() {
    localStorage.removeItem("jwt");
    alert("Wylogowano.");
    window.location.href = "/auth";
}

async function importEvents(type) {
    const endpoint = type === 'json' ? '/import' : '/import/xml';
    await doImport(endpoint);
}

async function importCryptos(type) {
    const endpoint = type === 'json' ? '/import/cryptos/json' : '/import/cryptos/xml';
    await doImport(endpoint);
}

loadInitialCounts();

async function loadInitialCounts() {
    const countRes = await fetch('/dbinfo');
    const counts = await countRes.json();

    let msg = `<p id="import-status"></p>`;
    msg += "<h3>Stan bazy danych:</h3>";
    msg += `<p><strong>Kryptowaluty:</strong> ${counts.cryptos}</p>`;
    msg += `<p><strong>Ceny:</strong> ${counts.prices}</p>`;
    msg += `<p><strong>Wydarzenia:</strong> ${counts.events}</p>`;

    document.getElementById("status").innerHTML = msg;
}

async function doImport(endpoint) {
    const buttons = document.querySelectorAll("button");
    buttons.forEach(btn => btn.disabled = true);

    document.getElementById("import-status").innerHTML = "<em>⏳ Trwa import danych...</em>";

    try {
        const res = await fetch(endpoint, {
            method: 'POST',
            headers: {
                'Authorization': 'Bearer ' + token
            }
        });

        const data = await res.json();
        const importStatus = document.getElementById("import-status");

        if (data.message) {
            importStatus.innerHTML = `<strong>${data.message}</strong>`;
        } else if (data.error) {
            importStatus.innerHTML = `<strong style='color:red;'>${data.error}</strong>`;
        } else {
            importStatus.innerHTML = `<strong style='color:red;'>Brak odpowiedzi.</strong>`;
        }

        const countRes = await fetch('/dbinfo');
        const counts = await countRes.json();

        let msg = "<h3>Aktualny stan bazy danych:</h3><ul>";
        msg += `<li><strong>Kryptowaluty:</strong> ${counts.cryptos}</li>`;
        msg += `<li><strong>Ceny:</strong> ${counts.prices}</li>`;
        msg += `<li><strong>Wydarzenia:</strong> ${counts.events}</li>`;
        msg += "</ul>";

        document.getElementById("status").innerHTML =
            importStatus.outerHTML + msg;

    } catch (err) {
        document.getElementById("import-status").innerHTML =
            `<strong style='color:red;'>❌ Wystąpił błąd podczas importu.</strong>`;
    } finally {
        buttons.forEach(btn => btn.disabled = false);
    }
}
