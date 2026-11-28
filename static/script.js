// Helper: build one table row from a list of values
function makeRow(values) {
    const tr = document.createElement('tr');
    values.forEach(value => {
        const td = document.createElement('td');
        td.textContent = value ?? '';
        tr.appendChild(td);
    });
    return tr;
}

// READ: ask Flask for GET /wines and fill the wine table
async function loadWines() {
    const response = await fetch('/wines');
    const wines = await response.json();

    const tbody = document.getElementById('wine-rows');
    tbody.innerHTML = '';
    wines.forEach(wine => {
        const tr = makeRow([wine.id, wine.name, wine.wine_type, wine.vintage]);

        const td = document.createElement('td');
        const editBtn = document.createElement('button');
        editBtn.textContent = 'Edit';
        editBtn.className = 'small secondary';
        editBtn.onclick = () => startEdit(wine);
        const deleteBtn = document.createElement('button');
        deleteBtn.textContent = 'Delete';
        deleteBtn.className = 'small';
        deleteBtn.onclick = () => deleteWine(wine.id, wine.name);
        td.append(editBtn, deleteBtn);
        tr.appendChild(td);

        tbody.appendChild(tr);
    });
}

// READ: ask Flask for GET /prices and fill the price table
async function loadPrices() {
    const response = await fetch('/prices');
    const prices = await response.json();

    const tbody = document.getElementById('price-rows');
    tbody.innerHTML = '';
    prices.forEach(p => {
        tbody.appendChild(makeRow([p.wine, p.store, p.city, '$' + p.price.toFixed(2)]));
    });
}

// CREATE or UPDATE: runs when you click Save
// No id in the hidden field -> POST /wines (new wine)
// An id in the hidden field  -> PUT /wines/<id> (edit that wine)
document.getElementById('wine-form').addEventListener('submit', async (event) => {
    event.preventDefault();  // stop the browser from reloading the page

    const id = document.getElementById('wine-id').value;
    const vintage = document.getElementById('vintage').value;
    const data = {
        name: document.getElementById('name').value,
        wine_type: document.getElementById('wine_type').value,
        vintage: vintage ? Number(vintage) : null
    };

    await fetch(id ? '/wines/' + id : '/wines', {
        method: id ? 'PUT' : 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(data)
    });

    resetForm();
    loadWines();
});

// EDIT: copy a wine's values into the form
function startEdit(wine) {
    document.getElementById('form-title').textContent = 'Edit wine #' + wine.id;
    document.getElementById('wine-id').value = wine.id;
    document.getElementById('name').value = wine.name;
    document.getElementById('wine_type').value = wine.wine_type;
    document.getElementById('vintage').value = wine.vintage ?? '';
    window.scrollTo(0, 0);
}

// DELETE: ask first, then DELETE /wines/<id>
async function deleteWine(id, name) {
    if (!confirm('Delete ' + name + '? Its prices will be deleted too.')) return;
    await fetch('/wines/' + id, { method: 'DELETE' });
    loadWines();
    loadPrices();
}

// Clear the form back to "Add a wine"
function resetForm() {
    document.getElementById('wine-form').reset();
    document.getElementById('wine-id').value = '';
    document.getElementById('form-title').textContent = 'Add a wine';
}

// When the page opens, load both tables
loadWines();
loadPrices();
