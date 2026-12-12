/**
 * 接口基础地址（Django，必须带 /api 前缀）。
 *
 * 应用启动时自动探测可用地址，同一个 APK 在两种环境下都能直接用：
 *  1) Android 模拟器（Pixel_5 等）          → http://10.0.2.2:8000/api
 *  2) USB 真机 + adb reverse tcp:8000 tcp:8000 → http://localhost:8000/api
 *
 * 探测方式：向候选地址发一次 GET /products/，任何 HTTP 响应（包括 401 未登录）
 * 都算「服务器在此」，结果缓存在内存里，一次会话只探测一次。
 *
 * 局域网真机（同一 WiFi）：把电脑 IP 填进 API_HOSTS.lan，并把 lan 放进 API_CANDIDATES 末尾，
 * 同时放行防火墙 8000 端口，然后重打 release 包。
 */
export const API_HOSTS = {
  /** USB 真机 + adb reverse，也等同于「adb reverse 后的模拟器」 */
  usb: 'http://localhost:8000/api',
  /** Android 模拟器里指向宿主机 localhost 的固定别名 */
  emulator: 'http://10.0.2.2:8000/api',
  /** 同一 WiFi 的真机，改成电脑局域网 IP 后再启用 */
  lan: 'http://[LAN_IP]:8000/api',
} as const;

/** 启动时按顺序并发探测的候选地址 */
export const API_CANDIDATES: string[] = [API_HOSTS.usb, API_HOSTS.emulator];

/** 探测全部失败时的兜底地址（模拟器场景最常见） */
export const BASE_URL = API_HOSTS.emulator;

const PROBE_TIMEOUT_MS = 1500;

let picked: string | null = null;
let pending: Promise<string> | null = null;

/** 探一个地址：只要能拿到 HTTP 响应就认为它可用 */
async function probe(url: string): Promise<string> {
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), PROBE_TIMEOUT_MS);
  try {
    await fetch(`${url}/products/`, { method: 'GET', signal: controller.signal });
    return url;
  } catch {
    throw new Error(`unreachable: ${url}`);
  } finally {
    clearTimeout(timer);
  }
}

/** 返回本次会话使用的接口地址（并发探测，结果缓存） */
export function resolveBaseUrl(): Promise<string> {
  if (picked) {
    return Promise.resolve(picked);
  }
  if (!pending) {
    pending = (async () => {
      const results = await Promise.allSettled(API_CANDIDATES.map(probe));
      const hits = results.flatMap(r => (r.status === 'fulfilled' ? [r.value] : []));
      picked = hits[0] ?? BASE_URL;
      return picked;
    })();
  }
  return pending;
}

/** 已确定的地址，未探测时为兜底值 */
export function getActiveBaseUrl(): string {
  return picked ?? BASE_URL;
}

/** 清空缓存（切换服务器 / 重试时用） */
export function resetBaseUrl(): void {
  picked = null;
  pending = null;
}
