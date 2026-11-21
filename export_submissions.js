(async () => {
  const PAGE_SIZE = 20;
  const DELAY_MS = 8000;
  const RETRIES = 3;
  const RETRY_DELAY_MS = 30000;
  const FILE_NAME = "leetcode_submissions.json";

  const sleep = (ms) => new Promise((resolve) => setTimeout(resolve, ms));

  const fetchPage = async (offset) => {
    for (let attempt = 1; ; attempt++) {
      const response = await fetch(`/api/submissions/?offset=${offset}&limit=${PAGE_SIZE}`);
      if (response.ok) {
        return response.json();
      }
      if (attempt >= RETRIES) {
        throw new Error(`HTTP ${response.status} at offset ${offset}`);
      }
      console.warn(`HTTP ${response.status} at offset ${offset}, retry ${attempt}/${RETRIES - 1} in ${RETRY_DELAY_MS / 1000} s`);
      await sleep(RETRY_DELAY_MS);
    }
  };

  const download = (data) => {
    const blob = new Blob([JSON.stringify(data)], { type: "application/json" });
    const link = document.createElement("a");
    link.href = URL.createObjectURL(blob);
    link.download = FILE_NAME;
    link.click();
    setTimeout(() => URL.revokeObjectURL(link.href), 10000);
  };

  if (location.hostname !== "leetcode.com") {
    alert("Run this from a leetcode.com tab.");
    return;
  }

  const answer = prompt("latest_id from config.json (0 = export everything):", "0");
  if (answer === null) {
    return;
  }
  const stopId = Number(answer.trim());
  if (!Number.isInteger(stopId) || stopId < 0) {
    alert("latest_id must be a non-negative integer.");
    return;
  }

  const submissions = [];
  let offset = 0;
  try {
    while (true) {
      const page = await fetchPage(offset);
      const dump = page.submissions_dump;
      const stopAt = dump.findIndex((submission) => submission.id === stopId);
      submissions.push(...(stopAt === -1 ? dump : dump.slice(0, stopAt)));
      console.log(`offset ${offset}: ${submissions.length} submissions exported`);
      if (stopAt !== -1 || !page.has_next || dump.length === 0) {
        break;
      }
      offset += dump.length;
      await sleep(DELAY_MS);
    }
  } catch (error) {
    alert(`Export aborted, nothing saved: ${error.message}`);
    return;
  }

  download({ stop_id: stopId, exported_at: new Date().toISOString(), submissions });
  console.log(`saved ${submissions.length} submissions to ${FILE_NAME}`);
})();
