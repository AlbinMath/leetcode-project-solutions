const products = document.querySelector("#products");
const cart = document.querySelector("#cart");
const totals = document.querySelector("#totals");
const status = document.querySelector("#status");
let busy = false;
const money = (cents) => "$" + (cents / 100).toFixed(2);
function element(tag, text, testId) {
    const node = document.createElement(tag);
    if (text !== undefined) node.textContent = text;
    if (testId) node.dataset.testId = testId;
    return node;
}
async function action(body) {
    if (busy) return;
    busy = true;
    try {
        const response = await fetch("/api/action", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(body),
        });
        if (!response.ok) throw new Error(await response.text());
        render(await response.json());
        status.textContent = "";
    } catch (error) {
        status.textContent = error.message;
    } finally {
        busy = false;
    }
}
function button(label, testId, operation, disabled = false) {
    const node = element("button", label, testId);
    node.disabled = disabled;
    node.addEventListener("click", () => action(operation));
    return node;
}
function render(state) {
    products.replaceChildren();
    cart.replaceChildren();
    for (const product of state.products) {
        const row = element("article");
        row.className = "product-item";
        row.dataset.productId = product.id;
        const image = element("img");
        image.src = "/" + product.id + ".svg";
        image.alt = product.name;
        row.append(
            image,
            element("h3", product.name),
            element("p", money(product.priceCents)),
        );
        if (product.cartQuantity === 0)
            row.append(
                button("Add to cart", "btn-item-add", {
                    action: "add",
                    productId: product.id,
                }),
            );
        else {
            const controls = element("div");
            controls.className = "quantity";
            controls.append(
                button("−", "btn-quantity-subtract", {
                    action: "update",
                    productId: product.id,
                    quantity: product.cartQuantity - 1,
                }),
                element("span", String(product.cartQuantity), "cart-quantity"),
                button(
                    "+",
                    "btn-quantity-add",
                    { action: "add", productId: product.id },
                    product.cartQuantity >= 1000000,
                ),
            );
            row.append(controls);
        }
        products.append(row);
    }
    if (state.empty) cart.append(element("p", "Your cart is empty"));
    state.items.forEach((item, index) => {
        const row = element("div");
        row.className = "cart-row";
        row.id = "cart-item-" + index;
        row.append(
            element("strong", item.name, "cart-item-name"),
            element("p", String(item.quantity), "cart-item-quantity"),
            element("span", money(item.lineTotalCents)),
        );
        cart.append(row);
    });
    totals.textContent =
        state.totalQuantity +
        (state.totalQuantity === 1 ? " item · " : " items · ") +
        money(state.totalPriceCents);
}
fetch("/api/state")
    .then((response) => response.json())
    .then(render)
    .catch((error) => {
        status.textContent = error.message;
    });
