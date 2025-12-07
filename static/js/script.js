
// Popup Calendar for Date Selection
(function(){
    // Should have a start and end date checker
    const popup = document.getElementById('datePopup');
    const toggleBtn = document.querySelector("button[onclick*=\"datePopup\"]");
    if (!popup || !toggleBtn) return;

    // Cache date inputs inside the popup
    const dateInputs = popup.querySelectorAll('input[type="date"]');
    
    // Toggle for popup calendar
    const mo = new MutationObserver(() => {
        if (!popup.classList.contains('hidden')) {
            positionPopup();
        }
    });
    mo.observe(popup, { attributes: true, attributeFilter: ['class'] });

    // Cancel function, Clear inputs and close date popup
    function cancelAndClose() {
        dateInputs.forEach(i => i.value = '');
        popup.classList.add('hidden');
    }

    function closeOnly() {
        popup.classList.add('hidden');
    }

    // Clicking outside is considered Cancel
    document.addEventListener('mousedown', (e) => {
        if (popup.classList.contains('hidden')) return;
        if (popup.contains(e.target)) return;
        if (toggleBtn.contains(e.target)) return;
        cancelAndClose();
    });

    // Keep selected dates)
    const applyBtn = document.getElementById('datePopupApply');
    if (applyBtn) applyBtn.addEventListener('click', () => closeOnly());
    if (applyBtn) {
        applyBtn.addEventListener('click', () => {
            const start = dateInputs[0].value;
            const end = dateInputs[1].value;
            
            if ((start && !end) || (!start && end)) {
                alert('Please fill both dates or leave both empty');
                cancelAndClose()
                return;
            }
            if (start && end && start > end) {
                alert('Start date must be before end date');
                cancelAndClose()
                return;
            }
            closeOnly();
        });
    }

    // Clear selected dates then close
    const closeBtn = document.getElementById('datePopupClose');
    if (closeBtn) closeBtn.addEventListener('click', () => cancelAndClose());

    // Esc acts like Cancel
    document.addEventListener('keydown', (e) => { if (e.key === 'Escape') cancelAndClose(); });
})();

// Ticker chips for Compare Page
let selectedTickers = [];
const maxLimit = 3;
document.getElementById("addTicker").addEventListener("click", addTicker);
function addTicker() {
    const ticker = document.getElementById("tickerInput").value.trim().toUpperCase();
    if (!ticker || selectedTickers.includes(ticker)) return;
    if (selectedTickers.length >= maxLimit) {
        alert("You can only compare up to 3 tickers");
        return;
    }
    selectedTickers.push(ticker);
    renderChips();
    document.getElementById("tickerInput").value = "";
}

// Render chips from the selectedTickers array
function renderChips() {
    const container = document.getElementById("chipContainer");
    container.innerHTML = "";
    if (selectedTickers.length === 0) {
        container.innerHTML = "<div class=\"px-2 gap-2 bg-gray-400 rounded flex text-center overflow-hidden whitespace-nowrap text-ellipsis\">No stocks selected</div>";
        return;
    }
    selectedTickers.forEach(t => {
        const chip = document.createElement("div");
        chip.className = "px-2 bg-gray-400 rounded flex text-center overflow-hidden whitespace-nowrap text-ellipsis";
        chip.innerHTML = `<span class="overflow-hidden whitespace-nowrap text-ellipsis" title="${t}">${t}</span><button type="button" class="ml-2 cursor-pointer" aria-label="Remove ${t}" onclick="removeTicker('${t}')">✕</button>`;
        container.appendChild(chip);
    });
}

// Allow Enter key to add ticker
document.getElementById("tickerInput").addEventListener("keyup", (e) => {
    if (e.key === "Enter") document.getElementById("addTicker").click();
});

// Remove ticker from selectedTickers array
function removeTicker(ticker) {
    selectedTickers = selectedTickers.filter(t => t !== ticker);
    renderChips();
}

// Call Flask only once when user presses Load, Compare Page Charts
document.getElementById("load_chart").addEventListener("click", () => {

    if (!selectedTickers.length) {
        alert("Please add at least one ticker.");
        return;
    }
    const form = document.createElement("form");
        form.method = "POST";
        form.action = "/compare";

    selectedTickers.forEach(ticker => {
        const input = document.createElement("input");
        input.type = "hidden";
        input.name = "tickers";
        input.value = ticker;
        form.appendChild(input);
    });
    document.body.appendChild(form);
    form.submit();
});

// Update main date picker based on popup selection
(function(){
    const apply = document.getElementById('datePopupApply');
    if (!apply) return;
    apply.addEventListener('click', function(){
        const start = document.querySelector('#datePopup input[name="start_date"]')?.value || '';
        const end = document.querySelector('#datePopup input[name="end_date"]')?.value || '';
        const dp = document.getElementById('datePicker');
        if (!dp) return;
        // Use end date when available, else start date.
        dp.value = end || start || '';
    });
})();