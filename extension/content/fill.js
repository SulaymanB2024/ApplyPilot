// Copyright (C) 2026 ApplyPilot contributors
// SPDX-License-Identifier: AGPL-3.0-only

(() => {
  "use strict";
  if (globalThis.__applyPilotFillInjected) return;
  globalThis.__applyPilotFillInjected = true;
  const SUBMIT_WORDS = /^(submit|apply|send|finish)(\s|$)/i;
  const CONTINUE_WORDS = /^(continue|next)$/i;
  let latest = {fields: [], states: [], planSha256: "", url: location.href};
  let fieldRealms = new Map();

  const label = (el) => (el.innerText || el.textContent || el.value || el.getAttribute("aria-label") || "").trim();
  const isAccountPage = () => Boolean(document.querySelector('input[type="password"]')) ||
    Array.from(document.querySelectorAll("h1,h2,h3,[role=heading]")).some(el => /\b(sign[ -]?in|log[ -]?in|create (an )?account|register)\b/i.test(label(el)));
  const mayClickContinue = (el) => el instanceof HTMLButtonElement && el.type === "button" &&
    CONTINUE_WORDS.test(label(el)) && !SUBMIT_WORDS.test(label(el));
  const isForbiddenControl = (el) => {
    if (!el) return true;
    const form = el.closest("form");
    return el.type === "submit" || SUBMIT_WORDS.test(label(el)) ||
      (Boolean(form) && el.tagName === "BUTTON" && !el.hasAttribute("type"));
  };
  const request = async (type, payload = {}) => {
    const response = await chrome.runtime.sendMessage({type, ...payload});
    if (response?.error) throw new Error(response.error);
    return response;
  };
  const state = (field, status, reason = "", observed = null) => ({field_id: field.field_id, question: field.label,
    status, reason, observed, value: observed});

  async function scan() {
    if (isAccountPage()) {
      latest = {...latest, fields: [], states: [{field_id: "account", question: "Account step", status: "needs_review",
        reason: "Sign in yourself, then press Scan"}]};
      return latest;
    }
    // Passwords are excluded by the canonical discovery program and again here at the trust boundary.
    fieldRealms = new Map();
    const fields = [];
    const visit = realm => {
      let found = [];
      try { found = realm.ApplyPilotDiscover ? realm.ApplyPilotDiscover() : []; } catch { return; }
      for (const field of found.filter(field => field.control_type !== "password")) {
        fields.push(field); fieldRealms.set(field.field_id, realm);
      }
      for (let index = 0; index < realm.frames.length; index += 1) {
        try { if (realm.frames[index].location.origin === location.origin) visit(realm.frames[index]); } catch { /* cross-origin */ }
      }
    };
    visit(globalThis);
    latest = {...latest, fields, states: fields.map(field => state(field, "needs_review", "Not planned yet")), url: location.href};
    return latest;
  }

  async function attachDocument(field, binding) {
    const realm = fieldRealms.get(field.field_id) || globalThis;
    const input = realm.document.querySelector(field.selector);
    if (!(input instanceof HTMLInputElement) || input.type !== "file") return state(field, "failed", "file_input_missing");
    const document = await request("APPLYPILOT_DOCUMENT", {documentId: binding.document_id, name: binding.name});
    const binary = atob(document.base64);
    const bytes = Uint8Array.from(binary, character => character.charCodeAt(0));
    const file = new realm.File([bytes], document.name, {type: document.mimeType});
    const transfer = new realm.DataTransfer(); transfer.items.add(file); input.files = transfer.files;
    input.dispatchEvent(new realm.Event("change", {bubbles: true, composed: true}));
    const observed = Array.from(input.files || []).map(item => item.name);
    return state(field, observed.includes(binding.name) ? "filled" : "failed", observed.includes(binding.name) ? "" : "file_readback_failed", observed);
  }

  async function fill() {
    if (isAccountPage()) return scan();
    if (!latest.fields.length) await scan();
    const payload = {url: location.href, title: document.title, employer: "", description: "", fields: latest.fields};
    const planned = await request("APPLYPILOT_PLAN", {payload});
    const plan = planned.plan || {};
    const planActions = new Map((plan.actions || []).map(action => [action.field_id, action]));
    const outcomes = [];
    for (const field of latest.fields) {
      if (field.control_type === "password") continue;
      if (planned.documents && planned.documents[field.field_id]) {
        outcomes.push(await attachDocument(field, planned.documents[field.field_id])); continue;
      }
      if (!Object.prototype.hasOwnProperty.call(planned.values || {}, field.field_id)) {
        const action = planActions.get(field.field_id) || {};
        outcomes.push(state(field, action.status || "skipped", action.reason || "No approved value")); continue;
      }
      const realm = fieldRealms.get(field.field_id) || globalThis;
      const write = realm.ApplyPilotWrite([field.selector, field.control_type, planned.values[field.field_id]]);
      const read = realm.ApplyPilotRead([field.selector]);
      const expected = planned.values[field.field_id];
      const observed = read.value;
      // A false member can be written before the selected radio/checkbox.
      // The final pass below still checks the completed group's validity.
      const booleanWrite = field.control_type === "checkbox" || field.control_type === "radio";
      const verified = write.ok && read.found && (!read.native_invalid || booleanWrite) && (String(observed) === String(expected) ||
        ((field.control_type === "checkbox" || field.control_type === "radio") && observed === Boolean(expected)));
      outcomes.push(state(field, verified ? "filled" : "failed", verified ? "" :
        (write.reason || (read.native_invalid ? "native_constraint_invalid" : "readback_mismatch")), observed));
    }
    // A later answer can make an earlier native value invalid without changing it.
    for (const field of latest.fields) {
      const index = outcomes.findIndex(outcome => outcome.field_id === field.field_id && outcome.status === "filled");
      if (index < 0 || !Object.prototype.hasOwnProperty.call(planned.values || {}, field.field_id)) continue;
      const realm = fieldRealms.get(field.field_id) || globalThis;
      const read = realm.ApplyPilotRead([field.selector]);
      if (read.native_invalid) outcomes[index] = state(field, "failed", "native_constraint_invalid", read.value);
    }
    latest = {...latest, states: outcomes, planSha256: plan.sha256 || planned.plan_sha256 || ""};
    await request("APPLYPILOT_RESULTS", {payload: {plan_sha256: latest.planSha256,
      url: location.href, actions: outcomes.map(({field_id, status, reason, observed}) => ({field_id, status, reason, observed}))}});
    const localSettings = await chrome.storage.local.get(["continuousFill", "autoContinue"]);
    const settings = planned.settings || {};
    if (!outcomes.some(outcome => outcome.status === "failed") &&
        (localSettings.continuousFill ?? settings.continuous_fill) && (localSettings.autoContinue ?? settings.auto_continue)) {
      const next = Array.from(document.querySelectorAll("button")).find(el => mayClickContinue(el) && !isForbiddenControl(el));
      if (next) next.click();
    }
    return latest;
  }

  async function saveAnswer(fieldId, value) {
    const field = latest.fields.find(item => item.field_id === fieldId);
    if (!field) throw new Error("field_not_found");
    return request("APPLYPILOT_ANSWERS", {payload: {field_id: fieldId,
      question: field.label, value, context_key: field.stable_key || "", url: location.href}});
  }
  const handle = async message => {
    if (message.type === "APPLYPILOT_SCAN") return scan();
    if (message.type === "APPLYPILOT_FILL") return fill();
    if (message.type === "APPLYPILOT_STATE") return latest;
    if (message.type === "APPLYPILOT_SAVE") return saveAnswer(message.fieldId, message.value);
    return null;
  };
  if (globalThis.chrome?.runtime?.onMessage) chrome.runtime.onMessage.addListener((message, _sender, reply) => {
    handle(message).then(reply, error => reply({error: error.message})); return true;
  });
  globalThis.ApplyPilotExtension = {scan, fill, saveAnswer, isAccountPage, isForbiddenControl, mayClickContinue, getState: () => latest};
})();
