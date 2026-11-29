"use strict";

const roleSelector = document.getElementById("role");
const storeFields = document.getElementById("vendor-fields");
if (roleSelector && storeFields) {
  function syncStoreFields() {
    const isVendor = roleSelector.value === "vendor";
    storeFields.hidden = !isVendor;
    storeFields.disabled = !isVendor;
    storeFields.querySelectorAll("input").forEach((input) => { input.required = isVendor; });
  }
  roleSelector.addEventListener("change", syncStoreFields);
  syncStoreFields();
}

const tracking = document.getElementById("tracking");
if (tracking) {
  async function checkStatus() {
    if (!document.hidden) {
      try {
        const response = await fetch(tracking.dataset.source, {
          credentials: "same-origin", cache: "no-store", headers: { Accept: "application/json" }
        });
        if (response.ok && response.headers.get("content-type")?.includes("application/json")) {
          const order = await response.json();
          if (String(order.revision) !== tracking.dataset.revision) {
            const notice = document.getElementById("tracking-update");
            notice.querySelector("span").textContent = "Order updated. Current status: " + order.label + ".";
            notice.hidden = false;
            return;
          }
        }
      } catch {
        // Keep the current page and retry when connectivity returns.
      }
    }
    window.setTimeout(checkStatus, 15000);
  }
  window.setTimeout(checkStatus, 15000);
}
