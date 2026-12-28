// Runs Next.js with its usage reporting switched off, and serves this computer only.
import { spawn } from "node:child_process";

const args = process.argv.slice(2);
if (args[0] !== "build") args.push("-H", "127.0.0.1");
const child = spawn(process.execPath, ["node_modules/next/dist/bin/next", ...args], {
  stdio: "inherit",
  env: { ...process.env, NEXT_TELEMETRY_DISABLED: "1" },
});
for (const signal of ["SIGINT", "SIGTERM"]) process.on(signal, () => child.kill(signal));
child.on("exit", (code) => process.exit(code ?? 1));
