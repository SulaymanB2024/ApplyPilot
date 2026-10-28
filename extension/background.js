// Copyright (C) 2026 ApplyPilot contributors
// SPDX-License-Identifier: AGPL-3.0-only

chrome.sidePanel.setPanelBehavior({openPanelOnActionClick: true}).catch(() => {});

const API = "http://127.0.0.1:47821";
const MESSAGE_TYPES = new Set([
  "APPLYPILOT_HEALTH",
  "APPLYPILOT_PLAN",
  "APPLYPILOT_DOCUMENT",
  "APPLYPILOT_RESULTS",
  "APPLYPILOT_ANSWERS",
]);

async function companionRequest(message) {
  const token = (await chrome.storage.local.get("companionToken")).companionToken || "";
  const routes = {
    APPLYPILOT_HEALTH: ["/v1/health", "GET"],
    APPLYPILOT_PLAN: ["/v1/plan", "POST"],
    APPLYPILOT_RESULTS: ["/v1/results", "POST"],
    APPLYPILOT_ANSWERS: ["/v1/answers", "POST"],
  };
  let path;
  let method;
  if (message.type === "APPLYPILOT_DOCUMENT") {
    path = `/v1/documents/${encodeURIComponent(message.documentId)}`;
    method = "GET";
  } else {
    [path, method] = routes[message.type];
  }
  const headers = {"X-ApplyPilot-Token": token};
  const options = {method, headers};
  if (method === "POST") {
    headers["Content-Type"] = "application/json";
    options.body = JSON.stringify(message.payload);
  }
  const response = await fetch(API + path, options);
  if (!response.ok) throw new Error(`companion_${response.status}`);
  if (message.type !== "APPLYPILOT_DOCUMENT") return response.json();
  const bytes = new Uint8Array(await response.arrayBuffer());
  let binary = "";
  for (let offset = 0; offset < bytes.length; offset += 0x8000) {
    binary += String.fromCharCode(...bytes.subarray(offset, offset + 0x8000));
  }
  return {base64: btoa(binary), name: message.name, mimeType: response.headers.get("Content-Type") || "application/octet-stream"};
}

chrome.runtime.onMessage.addListener((message, sender, reply) => {
  if (sender.id !== chrome.runtime.id || !message || !MESSAGE_TYPES.has(message.type)) return false;
  companionRequest(message).then(reply, error => reply({error: error.message}));
  return true;
});
