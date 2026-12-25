async function verifyBlockchain() {
  const response = await fetch("/api/verify-blockchain");
  const data = await response.json();
  alert(data.message);
}
