// Copyright (C) 2026 ApplyPilot contributors
// SPDX-License-Identifier: AGPL-3.0-only

const $ = id => document.getElementById(id);
async function activeMessage(message) {
  const [tab] = await chrome.tabs.query({active: true, currentWindow: true});
  if (!tab?.id) throw new Error("No active tab");
  return chrome.tabs.sendMessage(tab.id, message);
}
async function injectAndMessage(message) {
  const [tab] = await chrome.tabs.query({active: true, currentWindow: true});
  if (!tab?.id) throw new Error("No active tab");
  await chrome.scripting.executeScript({
    target: {tabId: tab.id, allFrames: true},
    files: ["generated/discover.js", "generated/write.js", "generated/read.js", "content/fill.js"],
  });
  return chrome.tabs.sendMessage(tab.id, message);
}
function render(result) {
  const list = $("fields"); list.textContent = "";
  $("account").hidden = !(result.states || []).some(item => item.field_id === "account");
  for (const item of result.states || []) {
    if ($("drafts").checked && item.status === "drafted") continue;
    const li = document.createElement("li");
    const title = document.createElement("div"); title.textContent = item.question || item.field_id;
    const status = document.createElement("span"); status.className = "status"; status.textContent = item.status.replaceAll("_", " ");
    const reason = document.createElement("small"); reason.className = "reason"; reason.textContent = item.reason || "Verified by read-back";
    li.append(title, status, reason);
    if (item.field_id !== "account") {
      const box = document.createElement("div"); box.className = "answer";
      const input = document.createElement("input"); input.value = item.value ?? item.observed ?? ""; input.setAttribute("aria-label", `Answer for ${item.question}`);
      const save = document.createElement("button"); save.textContent = "Save answer";
      save.onclick = async () => { await activeMessage({type: "APPLYPILOT_SAVE", fieldId: item.field_id, value: input.value}); save.textContent = "Saved"; };
      box.append(input, save); li.append(box);
    }
    list.append(li);
  }
}
async function settings() { return {continuousFill: $("continuous").checked, autoContinue: $("continue").checked, hideDrafts: $("drafts").checked}; }
async function persistSettings() { await chrome.storage.local.set(await settings()); }
$("connect").onclick = async () => {
  await chrome.storage.local.set({companionToken: $("token").value});
  try { const response = await chrome.runtime.sendMessage({type: "APPLYPILOT_HEALTH"}); $("connection").textContent = response?.ok ? "Connected" : "Token rejected"; }
  catch { $("connection").textContent = "Companion unavailable"; }
};
$("scan").onclick = async () => render(await injectAndMessage({type: "APPLYPILOT_SCAN"}));
$("fill").onclick = async () => render(await injectAndMessage({type: "APPLYPILOT_FILL"}));
for (const id of ["continuous", "continue", "drafts"]) $(id).onchange = async () => { await persistSettings(); if (id === "drafts") render(await activeMessage({type: "APPLYPILOT_STATE"})); };
(async () => { const saved = await chrome.storage.local.get(["companionToken", "continuousFill", "autoContinue", "hideDrafts"]); $("token").value = saved.companionToken || ""; $("continuous").checked = Boolean(saved.continuousFill); $("continue").checked = Boolean(saved.autoContinue); $("drafts").checked = Boolean(saved.hideDrafts); })();
