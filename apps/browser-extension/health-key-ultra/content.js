// HealthKey Authenticator — Content Script
(function() {
  'use strict';
  chrome.runtime.onMessage.addListener((msg) => {
    if (msg.action === "fillOTP" && msg.code) {
      const otp = document.querySelector('input[name*="otp"],input[id*="otp"],input[autocomplete="one-time-code"]');
      if (otp) { otp.value = msg.code; otp.dispatchEvent(new Event("input",{bubbles:true})); }
    }
  });
})();