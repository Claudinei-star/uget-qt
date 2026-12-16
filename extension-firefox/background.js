const HOST = "http://127.0.0.1:6801/add";
let capturaAtiva = true;

chrome.storage.local.get({ ativo: true }, (cfg) => { capturaAtiva = cfg.ativo; });
chrome.storage.onChanged.addListener((changes) => {
  if (changes.ativo) capturaAtiva = changes.ativo.newValue;
});

chrome.runtime.onInstalled.addListener(() => {
  chrome.contextMenus.removeAll(() => {
    chrome.contextMenus.create({
      id: "baixar-uget-qt",
      title: "Baixar com uGet Qt",
      contexts: ["link", "video", "audio", "image"]
    });
  });
});

function enviar(dados) {
  fetch(HOST, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(dados)
  }).catch(() => {});
}

chrome.contextMenus.onClicked.addListener((info, tab) => {
  if (info.menuItemId === "baixar-uget-qt") {
    const url = info.linkUrl || info.srcUrl;
    if (url) enviar({ url: url, referer: tab ? tab.url : "", filename: "" });
  }
});

chrome.downloads.onCreated.addListener((item) => {
  if (!capturaAtiva) return;
  const url = item.finalUrl || item.url || "";
  if (url.startsWith("http")) {
    chrome.downloads.cancel(item.id);
    chrome.downloads.erase({ id: item.id });
    enviar({ url: url, referer: item.referrer || "", filename: item.filename || "" });
  }
});
