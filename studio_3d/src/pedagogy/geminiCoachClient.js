export async function askGeminiCoach(question, simContext) {
  try {
    const res = await fetch('/api/coach', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ question, context: simContext }),
    });
    if (res.ok) {
      return await res.json();
    }
  } catch {
    // Offline fallback below
  }

  // Instant smart offline pedagogical response tailored to Groupe 08
  const q = (question || '').toLowerCase();
  if (q.includes('roam') || q.includes('21') || q.includes('marche') || q.includes('11r')) {
    return {
      reply:
        "Avec 802.11k/v/r et mobility_domain=a1b2, la borne partage la clé de session avant même que Tracy quitte AP-01 : la bascule chute de 469 ms à 21,4 ms sans couper la visio.",
      triggerMotionExplain: 'roaming',
      highlightElement: 'btn-toggle-kvr',
    };
  }
  if (q.includes('vlan 100') || q.includes('invit') || q.includes('drop') || q.includes('pare-feu')) {
    return {
      reply:
        "UPL-Invites empile trois boucliers : ap_isolate=1 empêche les invités de se voir, br-vlan100 les isole en 10.10.60.0/22, et la règle Firewall DROP bloque tout accès à 10.10.0.0/16.",
      triggerMotionExplain: 'vlan100',
      highlightElement: 'btn-test-guest',
    };
  }
  if (q.includes('canal') || q.includes('fréq') || q.includes('dfs') || q.includes('inter')) {
    return {
      reply:
        "Nous utilisons les canaux orthogonaux 1 / 6 / 11 en 2,4 GHz et 36 / 52 DFS / 100 DFS en 5 GHz (80 MHz) pour éliminer les interférences co-canal sur les 2 100 m².",
      triggerMotionExplain: 'spectrum',
      highlightElement: null,
    };
  }
  return {
    reply:
      `Sur UPL-Campus, ${simContext.activeApId} (RSSI ${simContext.activeRssi} dBm) relaie la requête 802.1X vers FreeRADIUS (${simContext.radiusPrimaryUp ? '10.10.56.41' : '10.10.56.42 secours'}) qui renvoie dynamiquement le VLAN 10, 20 ou 30.`,
    triggerMotionExplain: 'radius',
    highlightElement: 'btn-test-radius',
  };
}
