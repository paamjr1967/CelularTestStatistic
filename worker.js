// A dedicated worker keeps the editor responsive during simulation.
const base = "https://cdn.jsdelivr.net/pyodide/v0.29.3/full/";
async function boot() {
  importScripts(base + "pyodide.js");
  const py = await loadPyodide({ indexURL: base });
  await Promise.all([
    py.loadPackage(["numpy", "scipy"]),
    ...["estatpython.py", "catalogue.py", "mobile.py"].map(async (file) => {
      const reply = await fetch(file);
      if (!reply.ok) throw Error(file + " unavailable");
      py.FS.writeFile(file, await reply.text());
    }),
  ]);
  py.runPython("from mobile import handle");
  const call = py.globals.get("handle");
  self.onmessage = ({ data }) => {
    try {
      postMessage({
        token: data.token,
        ...JSON.parse(call(JSON.stringify(data))),
      });
    } catch (e) {
      postMessage({
        token: data.token,
        error: String(e).trim().split("\n").pop(),
      });
    }
  };
  postMessage({ ready: true });
}
boot().catch((e) => postMessage({ fatal: String(e) }));
