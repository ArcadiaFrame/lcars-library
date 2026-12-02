import { json } from '@sveltejs/kit';

export const API_VERSION = '1.0';

/** JSON response; errors use { error: { status, message } } so clients have one shape to handle. */
export const ok = (data: unknown) => json(data, { headers: { 'cache-control': 'no-store' } });
export const fail = (status: number, message: string) => json({ error: { status, message } }, { status });

export function listParam(sp: URLSearchParams, key: string): string[] {
  return sp.getAll(key).flatMap((v) => v.split(',')).map((s) => s.trim()).filter(Boolean);
}
export function intParam(sp: URLSearchParams, key: string): number | undefined {
  const v = sp.get(key);
  return v && /^-?\d{1,5}$/.test(v) ? Number(v) : undefined;
}
