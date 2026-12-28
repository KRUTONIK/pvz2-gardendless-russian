const catalog = /*__CATALOG__*/{};

function fingerprint(text) {
  let hash = 2166136261;
  for (let i = 0; i < text.length; i++) {
    hash = Math.imul(hash ^ text.charCodeAt(i), 16777619);
  }
  return text.length + "-" + (hash >>> 0).toString(16).padStart(8, "0");
}

export function setup(ctx) {
  ctx.unsafe.hooks.wrapMethod({
    className: "MultiLanguage",
    methodName: "getString",
    isStatic: true,
    handler({args, callNext}) {
      const [entry, ...rest] = args;
      if (typeof entry?.en !== "string" || typeof entry.ru === "string") {
        return callNext();
      }
      const ru = catalog[fingerprint(entry.en)];
      if (ru === undefined) return callNext();
      return callNext({...entry, ru}, ...rest);
    }
  });
}
