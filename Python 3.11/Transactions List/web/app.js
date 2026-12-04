const filters = document.querySelector("#filters");
const items = document.querySelector("#items");
const status = document.querySelector("#status");
let queue = Promise.resolve();
let demo;
function node(tag, text, testId) {
    const result = document.createElement(tag);
    if (text !== undefined) result.textContent = text;
    if (testId) result.dataset.testId = testId;
    return result;
}
function render(state) {
    filters.replaceChildren();
    items.replaceChildren();
    for (const filter of state.filters) {
        const button = node(
            "button",
            filter.filter[0].toUpperCase() + filter.filter.slice(1),
            filter.filter + "-button",
        );
        button.setAttribute("aria-pressed", String(filter.active));
        button.addEventListener("click", () =>
            action({ action: "filter", filter: filter.filter }),
        );
        filters.append(button);
    }
    if (state.items.length === 0) items.append(node("p", "No transactions"));
    for (const item of state.items) {
        const row = node("article", undefined, "transaction-item");
        row.className = "transaction-item";
        row.dataset.transactionId = String(item.id);
        for (const field of ["address", "amount", "city", "date"]) {
            const value = node("span", item[field], field);
            value.className = field;
            row.append(value);
        }
        items.append(row);
    }
}
function action(body) {
    queue = queue
        .then(async () => {
            const response = await fetch("/api/action", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify(body),
            });
            if (!response.ok)
                throw new Error("Complete TransactionsList before using the view.");
            render(await response.json());
            status.textContent = "";
        })
        .catch((error) => {
            status.textContent = error.message;
        });
    return queue;
}
document
    .querySelector("#replace")
    .addEventListener("click", () =>
        action({ action: "replace", transactions: demo.updated }),
    );
document
    .querySelector("#restore")
    .addEventListener("click", () =>
        action({ action: "replace", transactions: demo.initial }),
    );
Promise.all([
    fetch("/demo.json").then((response) => response.json()),
    fetch("/api/state").then((response) => {
        if (!response.ok)
            throw new Error("Complete TransactionsList before using the view.");
        return response.json();
    }),
])
    .then(([source, state]) => {
        demo = source;
        render(state);
    })
    .catch((error) => {
        status.textContent = error.message;
    });
