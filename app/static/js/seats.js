(function () {
  const hall = document.getElementById("hall");
  if (!hall) return;

  const rows = Number(hall.dataset.rows);
  const cols = Number(hall.dataset.cols);
  const vipRows = Number(hall.dataset.vipRows);
  const price = Number(hall.dataset.price);
  const vipPrice = Number(hall.dataset.vipPrice);
  const taken = new Set(hall.dataset.taken ? hall.dataset.taken.split(",") : []);
  const rowLabel = hall.dataset.rowLabel;
  const seatLabel = hall.dataset.seatLabel;
  const MAX = 6;
  const selected = new Map();

  const list = document.getElementById("selected-list");
  const totalEl = document.getElementById("total");
  const input = document.getElementById("seats-input");
  const button = document.getElementById("book-btn");
  const aisle = Math.ceil(cols / 2);

  const fmt = (n) => n.toLocaleString("ru-RU").replace(/,/g, " ") + " ₸";

  function render() {
    list.innerHTML = "";
    let total = 0;
    [...selected.entries()]
      .sort((a, b) => a[1].row - b[1].row || a[1].seat - b[1].seat)
      .forEach(([, s]) => {
        total += s.price;
        const li = document.createElement("li");
        li.innerHTML = `<span>${s.row} ${rowLabel}, ${s.seat} ${seatLabel}</span><strong>${fmt(s.price)}</strong>`;
        list.appendChild(li);
      });
    totalEl.textContent = fmt(total);
    if (input) input.value = [...selected.keys()].join(",");
    if (button) button.disabled = selected.size === 0;
  }

  for (let r = 1; r <= rows; r++) {
    const line = document.createElement("div");
    line.className = "hall__row";
    const label = document.createElement("span");
    label.className = "hall__label";
    label.textContent = r;
    line.appendChild(label);
    for (let s = 1; s <= cols; s++) {
      const key = `${r}-${s}`;
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "seat";
      btn.dataset.seat = key;
      btn.textContent = s;
      btn.title = `${r} ${rowLabel}, ${s} ${seatLabel}`;
      if (r <= vipRows) btn.classList.add("seat--vip");
      if (s === aisle + 1) btn.classList.add("seat--aisle");
      if (taken.has(key)) {
        btn.disabled = true;
        btn.classList.add("seat--taken");
      }
      btn.addEventListener("click", () => {
        if (selected.has(key)) {
          selected.delete(key);
          btn.classList.remove("seat--selected");
        } else if (selected.size < MAX) {
          selected.set(key, { row: r, seat: s, price: r <= vipRows ? vipPrice : price });
          btn.classList.add("seat--selected");
        }
        render();
      });
      line.appendChild(btn);
    }
    hall.appendChild(line);
  }
  render();
})();
