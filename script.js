function compare() {
    let product = document.getElementById("product").value;

    fetch("http://127.0.0.1:5000/compare", {
        method: "POST",
        headers: {
            "Content-Type": "application/json"
        },
        body: JSON.stringify({ product: product })
    })
    .then(res => res.json())
    .then(data => {
        document.getElementById("results").classList.remove("hidden");

        document.getElementById("amazonScore").innerText =
            "Score: " + data.amazon_score;

        document.getElementById("flipkartScore").innerText =
            "Score: " + data.flipkart_score;

        document.getElementById("bestPlatform").innerText =
            "🏆 Best Platform: " + data.best;
    })
    .catch(err => {
        console.error(err);
        alert("Error connecting backend");
    });
}