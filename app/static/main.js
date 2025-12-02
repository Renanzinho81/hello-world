const form = document.getElementById('charge-form');
const resultSection = document.getElementById('result');
const qrImage = document.getElementById('qr-image');
const qrText = document.getElementById('qr-text');
const statusBadge = document.getElementById('charge-status');
const txidField = document.getElementById('txid');
const errorBox = document.getElementById('error');
let pollTimer;

function setStatus(status) {
  statusBadge.textContent = status || '---';
  statusBadge.dataset.state = status;
}

async function pollStatus(txid) {
  if (pollTimer) clearInterval(pollTimer);
  pollTimer = setInterval(async () => {
    try {
      const statusResponse = await fetch(`/api/charges/${txid}`);
      if (!statusResponse.ok) {
        throw new Error('Falha ao consultar status');
      }
      const statusPayload = await statusResponse.json();
      setStatus(statusPayload.status || statusPayload.situacao || '---');
    } catch (err) {
      console.error(err);
    }
  }, 5000);
}

form.addEventListener('submit', async (event) => {
  event.preventDefault();
  errorBox.textContent = '';
  const amount = document.getElementById('amount').value;
  const payerName = document.getElementById('payerName').value;
  const payerTaxId = document.getElementById('payerTaxId').value;
  const description = document.getElementById('description').value;

  const payload = { amount, payerName, payerTaxId, description };
  form.querySelector('button').disabled = true;

  try {
    const response = await fetch('/api/charges', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    });

    if (!response.ok) {
      const { detail } = await response.json();
      throw new Error(detail || 'Erro ao criar cobrança');
    }

    const data = await response.json();
    resultSection.classList.remove('hidden');
    txidField.textContent = data.txid;
    setStatus(data.status || 'ATIVA');

    if (data.qrCodeImage) {
      qrImage.src = `data:image/png;base64,${data.qrCodeImage}`;
      qrImage.classList.remove('hidden');
    } else {
      qrImage.classList.add('hidden');
    }

    if (data.qrCodeText) {
      qrText.textContent = data.qrCodeText;
      qrText.parentElement.classList.remove('hidden');
    }

    pollStatus(data.txid);
  } catch (err) {
    errorBox.textContent = err.message;
  } finally {
    form.querySelector('button').disabled = false;
  }
});
