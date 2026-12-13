const el = id => document.getElementById(id);
const source = el('source'), result = el('result'), copyButton = el('copy');
const example = source.value;
function reset() {
  copyButton.disabled = true;
  copyButton.textContent = 'Copy diff';
  result.textContent = 'Run a review to see a proposed diff.';
  el('note').textContent = 'This check covers selected optional parameters with None defaults.';
}
source.oninput = reset;
el('example').onclick = () => {source.value = example; reset();};
el('review').onclick = async () => {
  reset();
  const code = source.value;
  try {
    const response = await fetch('/api/review', {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify({source:code})});
    const data = await response.json();
    if (source.value !== code) return;
    result.textContent = data.error || data.patch || 'No matching pattern found. Other bugs may still exist.';
    copyButton.disabled = !data.patch;
    if (data.patch) el('note').textContent = 'Use this change only if None means missing. Test omitted, empty and ordinary inputs before accepting.';
  } catch {
    result.textContent = 'Could not reach the local review service.';
  }
};
copyButton.onclick = async () => {
  try {await navigator.clipboard.writeText(result.textContent); copyButton.textContent = 'Copied';}
  catch {copyButton.textContent = 'Select the diff to copy manually';}
};
