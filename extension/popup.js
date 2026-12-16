const c = document.getElementById("c"); chrome.storage.local.get({ativo:true}, r => c.checked = r.ativo); c.onchange = () => chrome.storage.local.set({ativo: c.checked});
