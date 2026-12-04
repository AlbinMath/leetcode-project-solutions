const fields = ["number", "name", "month", "year", "cvv"];
const labels = {
    number: "Card number",
    name: "Cardholder name",
    month: "Expiration month",
    year: "Expiration year",
    cvv: "CVV",
};
const container = document.querySelector("#fields");
const status = document.querySelector("#status");
const submit = document.querySelector('[data-test-id="submit-button"]');
let queue = Promise.resolve();
let revision = 0;
let renderedRevision = -1;
let renderedState = null;
for (const field of fields) {
    const label = document.createElement("label");
    label.textContent = labels[field];
    const input = document.createElement("input");
    input.id = field;
    input.dataset.testId = field + "Input";
    input.type = "text";
    input.autocomplete = "off";
    label.append(input);
    const error = document.createElement("p");
    error.className = "error";
    error.dataset.testId = field + "InputError";
    label.append(error);
    container.append(label);
    input.addEventListener("input", () =>
        action({ action: "change", field, value: input.value }),
    );
    input.addEventListener("blur", () => {
        const acknowledgedField = renderedState?.fields[field];
        // Repeated blur is a no-op; keep Submit enabled through its click.
        if (
            renderedRevision === revision &&
            acknowledgedField?.touched &&
            acknowledgedField.value === input.value
        )
            return;
        action({ action: "blur", field });
    });
}
function render(state) {
    renderedState = state;
    renderedRevision = revision;
    for (const field of fields) {
        const input = document.querySelector("#" + field);
        if (input.value !== state.fields[field].value)
            input.value = state.fields[field].value;
        input.setAttribute(
            "aria-invalid",
            String(state.fields[field].error !== null),
        );
        document.querySelector(
            '[data-test-id="' + field + 'InputError"]',
        ).textContent = state.fields[field].error ?? "";
    }
    submit.disabled = !state.canSubmit;
}
function action(body) {
    const currentRevision = ++revision;
    submit.disabled = true;
    status.textContent = "";
    queue = queue
        .then(async () => {
            const response = await fetch("/api/action", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify(body),
            });
            if (!response.ok)
                throw new Error("Complete PaymentForm before using the form.");
            const state = await response.json();
            // A queued action may already contain a newer draft or reset.
            if (currentRevision === revision) render(state);
        })
        .catch((error) => {
            if (currentRevision === revision) status.textContent = error.message;
        });
    return queue;
}
document
    .querySelector("#reset")
    .addEventListener("click", () => action({ action: "reset" }));
document.querySelector("form").addEventListener("submit", (event) => {
    event.preventDefault();
    if (!submit.disabled) status.textContent = "Form is ready.";
});
fetch("/api/state")
    .then((response) => {
        if (!response.ok)
            throw new Error("Complete PaymentForm before using the form.");
        return response.json();
    })
    .then((state) => {
        if (revision === 0) render(state);
    })
    .catch((error) => {
        if (revision === 0) status.textContent = error.message;
    });
