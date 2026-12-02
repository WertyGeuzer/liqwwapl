let products = [];
let selectedBrand = null;
let selectedProduct = null;
let quantity = 1;
let cart = [];

const tg = window.Telegram?.WebApp;
tg?.ready();

async function loadProducts() {
    try {
        const response = await fetch("/products");
        products = await response.json();

        renderBrands();
    } catch (error) {
        document.getElementById("brands").innerText =
            "Не удалось загрузить товары.";
    }
}

function renderBrands() {
    const brands = [...new Set(products.map(p => p.brand))];
    const container = document.getElementById("brands");

    container.innerHTML = "";

    brands.forEach(brand => {
        const button = document.createElement("button");
        button.className = "card";
        button.textContent = brand;

        button.onclick = () => selectBrand(brand);

        container.appendChild(button);
    });
}

function selectBrand(brand) {
    selectedBrand = brand;
    selectedProduct = null;

    const flavors = products.filter(
        p => p.brand === brand && p.available === 1
    );

    const container = document.getElementById("flavors");
    container.innerHTML = "";

    flavors.forEach(product => {
        const button = document.createElement("button");

        button.className = "card";
        button.textContent =
            product.flavor + " — " + product.price + " zł";

        button.onclick = () => selectFlavor(product);

        container.appendChild(button);
    });
}

function selectFlavor(product) {
    selectedProduct = product;
    quantity = 1;

    document.getElementById("quantity").textContent = quantity;
    document.getElementById("price").textContent =
        (product.price * quantity).toFixed(2) + " zł";
}

function change(amount) {
    if (!selectedProduct) return;

    quantity = Math.max(1, quantity + amount);

    document.getElementById("quantity").textContent = quantity;

    document.getElementById("price").textContent =
        (selectedProduct.price * quantity).toFixed(2) + " zł";
}

function addToCart() {
    if (!selectedProduct) {
        alert("Сначала выбери вкус!");
        return;
    }

    const existing = cart.find(
        item => item.id === selectedProduct.id
    );

    if (existing) {
        existing.quantity += quantity;
    } else {
        cart.push({
            id: selectedProduct.id,
            brand: selectedProduct.brand,
            flavor: selectedProduct.flavor,
            price: Number(selectedProduct.price),
            quantity: quantity
        });
    }

    renderCart();
}

function renderCart() {
    const container = document.getElementById("cart");
    container.innerHTML = "";

    let total = 0;

    cart.forEach(item => {
        const sum = item.price * item.quantity;
        total += sum;

        const row = document.createElement("p");

        row.textContent =
            `${item.brand} / ${item.flavor} — ` +
            `${item.quantity} шт. — ${sum.toFixed(2)} zł`;

        container.appendChild(row);
    });

    document.getElementById("total").textContent =
        "Итого: " + total.toFixed(2) + " zł";
}

function checkout() {
    if (cart.length === 0) {
        alert("Корзина пока пустая!");
        return;
    }

    alert("Корзина готова! Оформление заказа подключим следующим этапом.");
}

loadProducts();