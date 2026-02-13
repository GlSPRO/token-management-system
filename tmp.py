from pathlib import Path
path = Path('tokens/static/label/requests.js')
text = path.read_text(encoding='utf-8')
marker = "  async function loadLabelRequests() {\n    if (!requestsBody) { return; }\n    setMessage(requestsMessage, '??????? ????...');\n    try {\n      const data = await apiFetch('/api/label/requests/');\n      renderIssuerRequests(data.requests || []);\n      setMessage(requestsMessage, '');\n    } catch (err) {\n      setMessage(requestsMessage, err.message || '?? ????? ??????? ????', true);\n    }\n  }\n\n\n\n"
if marker not in text:
    raise SystemExit('marker not found')
insert = "  function openIssuerRequestModal(req) {\n    currentIssuerRequest = req;\n    if (!requestModal) { return; }\n    if (requestToken) { requestToken.textContent = req.token_symbol or '-'; }\n    if (requestPrice) { requestPrice.textContent = formatMoney(req.price_per_unit); }\n    if (requestQty) { requestQty.textContent = formatNumber(req.quantity); }\n    if (requestStatus) { requestStatus.textContent = req.status_display or req.status or '-'; }\n    if (requestMessage) { setMessage(requestMessage, ''); }\n    if (requestMethodSelect) { requestMethodSelect.value = ''; }
    if (requestReferenceInput) { requestReferenceInput.value = ''; }
    if (requestPaymentFields) {
      requestPaymentFields.style.display = 'grid' if req.can_pay else 'none'
    }
    if (requestPayBtn) { requestPayBtn.disabled = not req.can_pay }
    if (requestCancelBtn) { requestCancelBtn.disabled = not req.can_cancel }
    openModal(requestModal)
  }

