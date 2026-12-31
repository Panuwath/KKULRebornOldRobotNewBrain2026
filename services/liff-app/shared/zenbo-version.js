(function (root) {
  function formatVersion(value, fallback = '—') {
    const match = typeof value === 'string'
      ? /^(?:v\.?)?(\d+\.\d+\.\d+)(?:[-+]([0-9a-z]+(?:[.-][0-9a-z]+)*))?$/i.exec(value.trim())
      : null;
    if (!match) return fallback;
    return match[2] ? `v.${match[1]} (${match[2]})` : `v.${match[1]}`;
  }

  if (typeof module === 'object' && module.exports) module.exports = formatVersion;
  else root.formatZenboVersion = formatVersion;
})(globalThis);
