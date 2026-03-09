let chart;

function getData() {
    const city = document.getElementById("city").value;

    fetch(`/get_weather?city=${city}`)
        .then(res => res.json())
        .then(data => {
            if (data.error) {
                alert(data.error);
                return;
            }

            document.getElementById("current").innerText = data.current_temp + " °C";
            document.getElementById("feels").innerText = data.feels_like;
            document.getElementById("pred3").innerText = data.pred_3h + " °C";
            document.getElementById("pred6").innerText = data.pred_6h + " °C";
            document.getElementById("min").innerText = data.min_temp;
            document.getElementById("max").innerText = data.max_temp;

            const aqiLevels = ["Good", "Fair", "Moderate", "Poor", "Very Poor"];
            document.getElementById("aqi").innerText = aqiLevels[data.aqi - 1];

            drawChart(data.times, data.temps);
        });
}

function drawChart(labels, temps) {
    const ctx = document.getElementById("tempChart");

    if (chart) chart.destroy();

    chart = new Chart(ctx, {
        type: "line",
        data: {
            labels: labels,
            datasets: [{
                label: "Temperature (°C)",
                data: temps,
                borderColor: "#00e5ff",
                backgroundColor: "rgba(0,229,255,0.2)",
                fill: true,
                tension: 0.3
            }]
        },
        options: {
            responsive: true,
            scales: {
                x: { ticks: { color: "#fff" } },
                y: { ticks: { color: "#fff" } }
            },
            plugins: {
                legend: { labels: { color: "#fff" } }
            }
        }
    });
}
